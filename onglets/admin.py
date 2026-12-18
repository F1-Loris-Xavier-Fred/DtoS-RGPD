import pandas as pd
import streamlit as st


def _est_admin() -> bool:
    """Vérifie si l'utilisateur connecté possède le rôle admin."""
    for cle in ("user", "utilisateur", "current_user", "auth_user", "profil"):
        val = st.session_state.get(cle)
        if isinstance(val, dict):
            role = str(val.get("role", "")).strip().lower()
            if role:
                return role == "admin"

    role_direct = str(
        st.session_state.get("role")
        or st.session_state.get("user_role")
        or ""
    ).strip().lower()
    return role_direct == "admin"


@st.cache_data(ttl=30)
def _charger_login_logs() -> pd.DataFrame:
    """Charge les logs de connexion depuis Snowflake (CONNEXIONS, LOGIN_LOGS ou JOURNAL_CONNEXIONS)."""
    if not _est_admin():
        return pd.DataFrame(
            columns=["id_evenement", "date_tentative", "nom_user", "statut", "motif", "navigateur"]
        )

    conn = st.connection("snowflake")
    requetes = [
        (
            """
            SELECT
                ID_EVENEMENT,
                HORODATAGE AS DATE_TENTATIVE,
                IDENTIFIANT_SAISI AS NOM_USER,
                RESULTAT AS STATUT,
                ADRESSE_IP AS MOTIF,
                NAVIGATEUR
            FROM DTOS.GOLD.CONNEXIONS
            ORDER BY HORODATAGE DESC
            """
        ),
        (
            """
            SELECT
                ID_EVENEMENT,
                DATE_TENTATIVE,
                NOM_USER,
                STATUT,
                MOTIF,
                NULL AS NAVIGATEUR
            FROM DTOS.GOLD.LOGIN_LOGS
            ORDER BY DATE_TENTATIVE DESC
            """
        ),
        (
            """
            SELECT
                ID_EVENEMENT,
                HORODATAGE AS DATE_TENTATIVE,
                IDENTIFIANT_SAISI AS NOM_USER,
                RESULTAT AS STATUT,
                ADRESSE_IP AS MOTIF,
                NAVIGATEUR
            FROM DTOS.GOLD.JOURNAL_CONNEXIONS
            ORDER BY HORODATAGE DESC
            """
        ),
    ]

    for sql in requetes:
        try:
            df = conn.query(sql, ttl=30)
            df.columns = df.columns.str.lower()
            return df
        except Exception:
            continue

    return pd.DataFrame(
        columns=["id_evenement", "date_tentative", "nom_user", "statut", "motif", "navigateur"]
    )


@st.cache_data(ttl=300)
def _charger_table_users() -> pd.DataFrame:
    """Charge les comptes applicatifs (admin / lecteur) depuis DTOS.GOLD.USERS."""
    conn = st.connection("snowflake")
    df = conn.query(
        """
        SELECT NOM_USER, ROLE
        FROM DTOS.GOLD.USERS
        WHERE LOWER(ROLE) IN ('admin', 'lecteur')
        ORDER BY ROLE, NOM_USER
        """,
        ttl=300,
    )
    df.columns = df.columns.str.lower()
    return df


@st.cache_data(ttl=60)
def _charger_table_rgpd(nom_table: str, order_by: str = "") -> pd.DataFrame:
    """Charge une table de preuve/statistiques RGPD si elle existe."""
    if not _est_admin():
        return pd.DataFrame()
    conn = st.connection("snowflake")
    clause_order = f" ORDER BY {order_by}" if order_by else ""
    try:
        df = conn.query(f"SELECT * FROM DTOS.GOLD.{nom_table}{clause_order}", ttl=60)
        df.columns = df.columns.str.lower()
        return df
    except Exception:
        return pd.DataFrame()


def _afficher_section_logs() -> None:
    if not _est_admin():
        st.error("Accès refusé : les logs de connexion sont réservés aux administrateurs.")
        return

    st.markdown("### Logs de connexion")

    with st.expander("Logs", expanded=True):
        col1, col2 = st.columns([4, 1], vertical_alignment="center")

        with col1:
            col_label, col_select = st.columns([1, 8], vertical_alignment="center")
            with col_label:
                st.markdown("**Statut**")
            with col_select:
                filtre_statut = st.selectbox(
                    "Statut",
                    options=["Tous", "SUCCESS", "FAILED"],
                    key="filtre_statut_logs",
                    label_visibility="collapsed",
                )

        with col2:
            if st.button("Rafraîchir les logs", key="btn_refresh_login_logs"):
                _charger_login_logs.clear()
                _charger_table_rgpd.clear()
                st.rerun()

        try:
            df_logs = _charger_login_logs()
        except Exception as exc:
            st.error(f"Impossible de charger les logs de connexion : {exc}")
            return

        if df_logs.empty:
            st.info("Aucune tentative de connexion enregistrée pour le moment.")
            return

        df_filtre = df_logs.copy()
        if filtre_statut != "Tous" and "statut" in df_filtre.columns:
            df_filtre = df_filtre[
                df_filtre["statut"].astype(str).str.upper().str.startswith(filtre_statut)
            ]

        st.dataframe(df_filtre, width="stretch", hide_index=True)


def _afficher_section_rgpd() -> None:
    st.markdown("### Preuves et statistiques RGPD")

    col_tri, col_stats = st.columns(2)
    with col_tri:
        st.markdown("**Journal des procédures (`JOURNAL_TRI`)**")
        df_journal = _charger_table_rgpd("JOURNAL_TRI", "HORODATAGE DESC")
        if df_journal.empty:
            st.info("Aucune exécution enregistrée dans `JOURNAL_TRI`.")
        else:
            st.dataframe(df_journal, width="stretch", hide_index=True)

    with col_stats:
        st.markdown("**Statistiques anonymes (`STATISTIQUES_ANONYMES`)**")
        df_stats = _charger_table_rgpd("STATISTIQUES_ANONYMES", "ID_STATISTIQUE DESC")
        if df_stats.empty:
            st.info("Aucune statistique anonyme archivée dans `STATISTIQUES_ANONYMES`.")
        else:
            st.dataframe(df_stats, width="stretch", hide_index=True)


def afficher() -> None:
    """Affiche l'onglet d'administration réservé aux utilisateurs admin."""
    st.subheader("Administration — Utilisateurs & RGPD")

    if not _est_admin():
        st.error("Accès refusé : cet onglet est réservé aux administrateurs.")
        st.stop()

    try:
        df_users = _charger_table_users()
    except Exception as exc:
        st.error(f"Impossible de charger la table des utilisateurs : {exc}")
        return

    if df_users is None or df_users.empty:
        st.info("Aucun utilisateur applicatif trouvé dans la table `USERS`.")
    else:
        df_affichage = df_users.copy()
        recherche = st.text_input(
            "Rechercher un utilisateur applicatif",
            placeholder="Filtrer sur les colonnes affichées...",
            key="filtre_admin_users",
        ).strip().lower()

        if recherche:
            masque = df_affichage.apply(
                lambda ligne: ligne.astype(str).str.lower().str.contains(recherche, na=False).any(),
                axis=1,
            )
            df_affichage = df_affichage[masque]

        st.caption(f"{len(df_affichage)} utilisateur(s) affiché(s) sur {len(df_users)}")
        st.dataframe(df_affichage, width="stretch", hide_index=True)

    st.divider()
    _afficher_section_logs()
    st.divider()
    _afficher_section_rgpd()
