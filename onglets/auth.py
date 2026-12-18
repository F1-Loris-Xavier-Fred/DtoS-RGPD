from datetime import datetime
import uuid
from zoneinfo import ZoneInfo
import bcrypt
import streamlit as st


def verify_password(password: str, hashed: str) -> bool:
    """Vérifie un mot de passe contre un hash bcrypt stocké en base."""
    if not password or not hashed or not str(hashed).startswith("$2"):
        return False
    try:
        return bcrypt.checkpw(password.encode("utf-8"), str(hashed).encode("utf-8"))
    except ValueError:
        return False


def enregistrer_tentative_login(nom_user: str, succes: bool, motif: str) -> None:
    """Enregistre une tentative de connexion (succès ou échec) dans Snowflake."""
    horodatage_paris = datetime.now(ZoneInfo("Europe/Paris"))
    evenement = {
        "id_evenement": f"APP{uuid.uuid4().hex[:7].upper()}",
        "horodatage": horodatage_paris.astimezone(ZoneInfo("UTC")).replace(tzinfo=None),
        "identifiant_saisi": (nom_user or "").strip() or "<vide>",
        "resultat": "SUCCESS" if succes else "FAILED",
        "motif": motif,
    }

    user = st.session_state.get("user")
    if isinstance(user, dict) and str(user.get("role", "")).strip().lower() == "admin":
        historique = st.session_state.setdefault("connexions", [])
        historique.append(
            {
                "id_evenement": evenement["id_evenement"],
                "date_tentative": horodatage_paris.strftime("%Y-%m-%d %H:%M:%S %Z"),
                "nom_user": evenement["identifiant_saisi"],
                "statut": evenement["resultat"],
                "motif": evenement["motif"],
            }
        )
    else:
        st.session_state.pop("connexions", None)

    conn = st.connection("snowflake")
    sql = """
        INSERT INTO DTOS.GOLD.CONNEXIONS (
            ID_EVENEMENT,
            HORODATAGE,
            IDENTIFIANT_SAISI,
            ADRESSE_IP,
            RESULTAT,
            NAVIGATEUR
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """

    raw_conn = conn.raw_connection
    cursor = raw_conn.cursor()
    try:
        cursor.execute(
            sql,
            (
                evenement["id_evenement"],
                evenement["horodatage"],
                evenement["identifiant_saisi"],
                None,
                f"{evenement['resultat']} - {evenement['motif']}",
                "Streamlit",
            ),
            _force_qmark_paramstyle=True,
        )
        raw_conn.commit()
    finally:
        cursor.close()


def verifier_connexion(nom_user: str, mdp_user: str) -> tuple[dict | None, str]:
    """Vérifie les identifiants contre DTOS.GOLD.USERS (comptes applicatifs uniquement)."""
    identifiant = (nom_user or "").strip()
    if not identifiant or not mdp_user:
        return None, "Identifiant ou mot de passe vide"

    conn = st.connection("snowflake")
    df = conn.query(
        """
        SELECT ID_USER, NOM_USER, MDP_USER, ROLE
        FROM DTOS.GOLD.USERS
        WHERE NOM_USER = :1
        """,
        params=[identifiant],
        ttl=0,
    )
    if df.empty:
        return None, "Utilisateur introuvable"

    df.columns = df.columns.str.upper()
    role = str(df.iloc[0]["ROLE"]).strip().lower()
    if role not in {"admin", "lecteur"}:
        return None, "Compte non autorisé sur l'application"

    hash_en_base = df.iloc[0]["MDP_USER"]
    if verify_password(mdp_user, hash_en_base):
        return (
            {
                "id_user": int(df.iloc[0]["ID_USER"]),
                "nom_user": df.iloc[0]["NOM_USER"],
                "role": df.iloc[0]["ROLE"],
            },
            "Connexion réussie",
        )

    return None, "Mot de passe incorrect"


def gerer_acces() -> bool:
    """Affiche le formulaire de connexion si non connecté, ou le bouton de déconnexion en sidebar."""
    if "user" not in st.session_state:
        st.session_state["user"] = None

    if st.session_state["user"] is not None:
        user = st.session_state["user"]
        with st.sidebar:
            st.markdown(f"Connecté : **{user['nom_user']}** (`{user['role']}`)")
            if st.button("Se déconnecter", width="stretch"):
                st.session_state["user"] = None
                st.rerun()
        return True

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("Accès Data to Survive")
        with st.form("form_login"):
            nom = st.text_input("Identifiant")
            mdp = st.text_input("Mot de passe", type="password")
            if st.form_submit_button("Se connecter", width="stretch"):
                user_info, motif = verifier_connexion(nom, mdp)
                enregistrer_tentative_login(nom, succes=user_info is not None, motif=motif)
                if user_info:
                    st.session_state["user"] = user_info
                    st.rerun()
                else:
                    st.error("Identifiant ou mot de passe incorrect.")

    return False
