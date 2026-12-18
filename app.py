"""
Tableau de bord Data to Survive — F1 (1996–2026).

Lancement : streamlit run app.py
"""

import base64
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

# st.set_page_config doit être appelé avant toute autre commande Streamlit
st.set_page_config(
    page_title="Data to Survive — F1 Performance",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded",
)

from onglets.auth import gerer_acces
# Verrou d'accès : bloque toute l'application tant que l'utilisateur n'est pas loggé
if not gerer_acces():
    st.stop()

from onglets import accueil, admin, circuits, ecuries, entonnoir, graph
from onglets.circuits import construire_mapping_circuits, formater_nom_circuit

# =============================================================================
# CONFIGURATION & CONSTANTES
# =============================================================================
GOLD_DIR = Path("data/03_gold")
IMAGE_BANDEAU_PATH = Path("assets/la_team.jpg")
SVG_F1_PATH = Path("assets/f1-triple.svg")

# Slugs reconnus pour pré-sélectionner les 5 circuits emblématiques du projet
CIRCUITS_CIBLES_SLUGS = {
    "monza",
    "monaco",
    "spa",
    "spa-francorchamps",
    "silverstone",
    "suzuka",
}

# Plages de saisons associées aux ères réglementaires (None = tout l'historique)
ERES = {
    "Toute l'ère moderne (1997–2026)": (1997, 2026),
    "Tout l'historique disponible": None,
    "V10 (1997–2005)": (1997, 2005),
    "V8 (2006–2013)": (2006, 2013),
    "V6 Hybride (2014–2016)": (2014, 2016),
    "Aéro (2017–2021)": (2017, 2021),
    "Effet de sol (2022–2025)": (2022, 2025),
}


# =============================================================================
# FONCTIONS UTILITAIRES & CHARGEMENT DES DONNÉES
# =============================================================================
def charger_css(chemin: str = "assets/style.css") -> None:
    """Injecte la feuille de style CSS globale dans l'application Streamlit."""
    css_path = Path(chemin)
    if css_path.exists():
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


@st.cache_data
def _charger_image_base64(chemin: Path) -> str | None:
    """Encode une image locale (SVG, PNG ou JPEG) en URI data base64."""
    if not chemin.exists():
        return None
    suffix = chemin.suffix.lower()
    if suffix == ".svg":
        mime = "image/svg+xml"
    elif suffix == ".png":
        mime = "image/png"
    else:
        mime = "image/jpeg"
    b64 = base64.b64encode(chemin.read_bytes()).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def _afficher_bandeau_global(titre: str = "Data to Survive — Vitesse & Chronos F1") -> None:
    """Affiche le bandeau d'en-tête avec image de fond (ou en-tête simple en repli)."""
    img_uri = _charger_image_base64(IMAGE_BANDEAU_PATH)
    svg_uri = _charger_image_base64(SVG_F1_PATH)

    svg_html = (
        f'<img class="app-banner-svg" src="{svg_uri}" alt="F1 FLX" />'
        if svg_uri
        else ""
    )

    if not img_uri:
        st.markdown(
            f"""
            <div class="app-header-fallback">
                <h1>{titre}</h1>
                {svg_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        f"""
        <div class="app-banner">
            <img class="app-banner-bg" src="{img_uri}" alt="" />
            <div class="app-banner-title-row">
                <h1>{titre}</h1>
                {svg_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data
def charger_donnees_gold_csv() -> tuple[ # Obsolète mais on garde au cas où
    pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame
]:
    """Charge et prépare les tables Gold (normalisation, dédoublonnage et jointures)."""
    circuits_path = GOLD_DIR / "circuits.csv"
    gp_path = GOLD_DIR / "grand_prix.csv"
    status_path = GOLD_DIR / "status.csv"
    laps_path = GOLD_DIR / "resultats_laps.csv"
    ecuries_path = GOLD_DIR / "ecuries.csv"
    pilotes_path = GOLD_DIR / "pilotes.csv"

    df_circuits = pd.read_csv(circuits_path, encoding="utf-8") if circuits_path.exists() else pd.DataFrame()
    df_gp = pd.read_csv(gp_path, encoding="utf-8") if gp_path.exists() else pd.DataFrame()
    df_status = pd.read_csv(status_path, encoding="utf-8") if status_path.exists() else pd.DataFrame()
    df_laps = pd.read_csv(laps_path, encoding="utf-8", low_memory=False) if laps_path.exists() else pd.DataFrame()
    df_ecuries = pd.read_csv(ecuries_path, encoding="utf-8") if ecuries_path.exists() else pd.DataFrame()
    df_pilotes = pd.read_csv(pilotes_path, encoding="utf-8") if pilotes_path.exists() else pd.DataFrame()

    # Harmonise la colonne statut selon les versions d'export CSV
    if not df_laps.empty and "id_status" in df_laps.columns and "id_statu" not in df_laps.columns:
        df_laps = df_laps.rename(columns={"id_status": "id_statu"})

    if not df_pilotes.empty and "id_pilote" in df_pilotes.columns:
        df_pilotes = df_pilotes.drop_duplicates(subset=["id_pilote"]).reset_index(drop=True)

    # Ajoute un libellé lisible à chaque circuit pour les filtres et graphiques
    if not df_circuits.empty:
        df_circuits["id_circuit"] = pd.to_numeric(df_circuits["id_circuit"], errors="coerce").astype("Int64")
        slug_col = "ref_circuit" if "ref_circuit" in df_circuits.columns else "nom_circuit"
        nom_col = "nom_officiel" if "nom_officiel" in df_circuits.columns else "nom_circuit"
        df_circuits["label_circuit"] = df_circuits.apply(
            lambda r: formater_nom_circuit(r.get(slug_col, ""), r.get(nom_col)),
            axis=1,
        )

    # Enrichit les tours avec la saison, le circuit et les informations du Grand Prix
    if not df_laps.empty and not df_gp.empty:
        df_laps = df_laps.merge(
            df_gp[["id_grand_prix", "id_saison", "id_circuit", "nom_grand_prix", "date_grand_prix"]],
            on="id_grand_prix",
            how="left",
        )
        df_laps["annee"] = pd.to_numeric(df_laps["id_saison"], errors="coerce")

    return df_circuits, df_gp, df_status, df_laps, df_ecuries, df_pilotes


@st.cache_data(ttl=60)
def charger_clients_analyse() -> pd.DataFrame:
    """Charge la table pseudonymisée CLIENTS_ANALYSE depuis Snowflake."""
    conn = st.connection("snowflake")
    try:
        df = conn.query(
            """
            SELECT ID_CLIENT, TRANCHE_AGE, DATE_DERNIER_CONTACT,
                   NB_ACHATS, MONTANT_TOTAL_EUR, CONSENTEMENT_NEWSLETTER, CANAL_ACQUISITION
            FROM DTOS.GOLD.CLIENTS_ANALYSE
            """,
            ttl=60,
        )
        df.columns = df.columns.str.lower()
        return df
    except Exception:
        return pd.DataFrame()


def _afficher_onglet_clients() -> None:
    """Affiche les analyses clients à partir de la table pseudonymisée CLIENTS_ANALYSE."""
    st.subheader("Analyse Clients (table pseudonymisée `CLIENTS_ANALYSE`)")
    df_clients = charger_clients_analyse()
    if df_clients.empty:
        st.info("La table `CLIENTS_ANALYSE` est vide ou absente. Exécutez `scripts/tri_rgpd.py` pour l'alimenter.")
        return

    df = df_clients.copy()
    df["nb_achats"] = pd.to_numeric(df["nb_achats"], errors="coerce").fillna(0)
    df["montant_total_eur"] = pd.to_numeric(df["montant_total_eur"], errors="coerce").fillna(0.0)
    df["consentement_newsletter"] = df["consentement_newsletter"].fillna(False).astype(bool)

    nb_total = len(df)
    ca_total = float(df["montant_total_eur"].sum())
    taux_fideles = float((df["nb_achats"] >= 2).mean() * 100) if nb_total else 0.0
    taux_newsletter = float(df["consentement_newsletter"].mean() * 100) if nb_total else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Clients actifs (pseudonymisés)", f"{nb_total}")
    k2.metric("Chiffre d'affaires total", f"{ca_total:,.2f} €".replace(",", " "))
    k3.metric("Clients fidèles (>= 2 achats)", f"{taux_fideles:.1f} %")
    k4.metric("Consentement newsletter", f"{taux_newsletter:.1f} %")

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        ca_age = (
            df.groupby("tranche_age", as_index=False)["montant_total_eur"]
            .sum()
            .sort_values("tranche_age")
        )
        fig_age = px.bar(
            ca_age,
            x="tranche_age",
            y="montant_total_eur",
            title="Chiffre d'affaires par tranche d'âge",
            labels={"tranche_age": "Tranche d'âge", "montant_total_eur": "CA (€)"},
        )
        st.plotly_chart(fig_age, width="stretch")

    with col_g2:
        canaux = (
            df.groupby("canal_acquisition", as_index=False)
            .agg(nb_clients=("id_client", "count"), ca=("montant_total_eur", "sum"))
            .sort_values("nb_clients", ascending=False)
        )
        fig_canal = px.bar(
            canaux,
            x="canal_acquisition",
            y="nb_clients",
            title="Clients par canal d'acquisition",
            labels={"canal_acquisition": "Canal", "nb_clients": "Nombre de clients"},
        )
        st.plotly_chart(fig_canal, width="stretch")

    st.caption("Aperçu sans aucune donnée directement identifiante (`ID_CLIENT` en HMAC-SHA256).")
    st.dataframe(df.head(20), width="stretch", hide_index=True)

@st.cache_data
def charger_donnees_gold() -> tuple[
    pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame
]:
    """Charge et prépare les tables Gold depuis Snowflake"""
    conn = st.connection("snowflake")

    def lire_table(nom_table: str) -> pd.DataFrame:
        df = conn.query(f"SELECT * FROM DTOS.GOLD.{nom_table}", ttl=60)
        df.columns = df.columns.str.lower()
        return df

    df_circuits = lire_table("CIRCUITS")
    df_gp = lire_table("GRAND_PRIX")
    df_status = lire_table("STATUS")
    df_laps = lire_table("RESULTATS_LAPS")
    df_ecuries = lire_table("ECURIES")
    df_pilotes = lire_table("PILOTES")

    # Convertit LAP_TIME (objet datetime.time côté Snowflake) au format texte attendu par les onglets
    if not df_laps.empty and "lap_time" in df_laps.columns:
        df_laps["lap_time"] = df_laps["lap_time"].apply(
            lambda x: str(x) if pd.notna(x) else None
        )

    if not df_pilotes.empty and "id_pilote" in df_pilotes.columns:
        df_pilotes = df_pilotes.drop_duplicates(subset=["id_pilote"]).reset_index(drop=True)

    # Ajoute un libellé lisible à chaque circuit pour les filtres et graphiques
    if not df_circuits.empty:
        df_circuits["id_circuit"] = pd.to_numeric(df_circuits["id_circuit"], errors="coerce").astype("Int64")
        slug_col = "ref_circuit" if "ref_circuit" in df_circuits.columns else "nom_circuit"
        nom_col = "nom_officiel" if "nom_officiel" in df_circuits.columns else "nom_circuit"
        df_circuits["label_circuit"] = df_circuits.apply(
            lambda r: formater_nom_circuit(r.get(slug_col, ""), r.get(nom_col)),
            axis=1,
        )

    # Enrichit les tours avec la saison, le circuit et les informations du Grand Prix
    if not df_laps.empty and not df_gp.empty:
        df_laps = df_laps.merge(
            df_gp[["id_grand_prix", "id_saison", "id_circuit", "nom_grand_prix", "date_grand_prix"]],
            on="id_grand_prix",
            how="left",
        )
        df_laps["annee"] = pd.to_numeric(df_laps["id_saison"], errors="coerce")

    return df_circuits, df_gp, df_status, df_laps, df_ecuries, df_pilotes


@st.cache_data(ttl=60)
def charger_clients_analyse() -> pd.DataFrame:
    """Charge la table pseudonymisée CLIENTS_ANALYSE depuis Snowflake."""
    conn = st.connection("snowflake")
    try:
        df = conn.query(
            """
            SELECT ID_CLIENT, TRANCHE_AGE, DATE_DERNIER_CONTACT,
                   NB_ACHATS, MONTANT_TOTAL_EUR, CONSENTEMENT_NEWSLETTER, CANAL_ACQUISITION
            FROM DTOS.GOLD.CLIENTS_ANALYSE
            """,
            ttl=60,
        )
        df.columns = df.columns.str.lower()
        return df
    except Exception:
        return pd.DataFrame()


def _afficher_onglet_clients() -> None:
    """Affiche les analyses clients à partir de la table pseudonymisée CLIENTS_ANALYSE."""
    st.subheader("Analyse Clients (table pseudonymisée `CLIENTS_ANALYSE`)")
    df_clients = charger_clients_analyse()
    if df_clients.empty:
        st.info("La table `CLIENTS_ANALYSE` est vide ou absente. Exécutez `scripts/tri_rgpd.py` pour l'alimenter.")
        return

    df = df_clients.copy()
    df["nb_achats"] = pd.to_numeric(df["nb_achats"], errors="coerce").fillna(0)
    df["montant_total_eur"] = pd.to_numeric(df["montant_total_eur"], errors="coerce").fillna(0.0)
    df["consentement_newsletter"] = df["consentement_newsletter"].fillna(False).astype(bool)

    nb_total = len(df)
    ca_total = float(df["montant_total_eur"].sum())
    taux_fideles = float((df["nb_achats"] >= 2).mean() * 100) if nb_total else 0.0
    taux_newsletter = float(df["consentement_newsletter"].mean() * 100) if nb_total else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Clients actifs (pseudonymisés)", f"{nb_total}")
    k2.metric("Chiffre d'affaires total", f"{ca_total:,.2f} €".replace(",", " "))
    k3.metric("Clients fidèles (>= 2 achats)", f"{taux_fideles:.1f} %")
    k4.metric("Consentement newsletter", f"{taux_newsletter:.1f} %")

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        ca_age = (
            df.groupby("tranche_age", as_index=False)["montant_total_eur"]
            .sum()
            .sort_values("tranche_age")
        )
        fig_age = px.bar(
            ca_age,
            x="tranche_age",
            y="montant_total_eur",
            title="Chiffre d'affaires par tranche d'âge",
            labels={"tranche_age": "Tranche d'âge", "montant_total_eur": "CA (€)"},
        )
        st.plotly_chart(fig_age, width="stretch")

    with col_g2:
        canaux = (
            df.groupby("canal_acquisition", as_index=False)
            .agg(nb_clients=("id_client", "count"), ca=("montant_total_eur", "sum"))
            .sort_values("nb_clients", ascending=False)
        )
        fig_canal = px.bar(
            canaux,
            x="canal_acquisition",
            y="nb_clients",
            title="Clients par canal d'acquisition",
            labels={"canal_acquisition": "Canal", "nb_clients": "Nombre de clients"},
        )
        st.plotly_chart(fig_canal, width="stretch")

    st.caption("Aperçu sans aucune donnée directement identifiante (`ID_CLIENT` en HMAC-SHA256).")
    st.dataframe(df.head(20), width="stretch", hide_index=True)

charger_css()
df_circuits, df_gp, df_status, df_laps, df_ecuries, df_pilotes = charger_donnees_gold()

# =============================================================================
# BARRE LATÉRALE
# =============================================================================
logo_texte_path = Path("assets/logo_text_color.png")
if logo_texte_path.exists():
    st.sidebar.image(str(logo_texte_path), width='stretch')
else:
    st.sidebar.caption("Vitesse & Chronos en course")

st.sidebar.divider()
st.sidebar.subheader("Filtres")

mapping_circuits = construire_mapping_circuits(df_circuits, df_gp)

ids_disponibles: list[int] = []
if not df_circuits.empty and "id_circuit" in df_circuits.columns:
    ids_disponibles.extend(
        int(x) for x in df_circuits["id_circuit"].dropna().unique().tolist()
    )
if not df_gp.empty and "id_circuit" in df_gp.columns:
    for x in pd.to_numeric(df_gp["id_circuit"], errors="coerce").dropna().unique().tolist():
        cid = int(x)
        if cid not in ids_disponibles:
            ids_disponibles.append(cid)

# Regroupe plusieurs identifiants sous un même libellé (ex. variantes d'un même circuit)
label_to_ids: dict[str, list[int]] = {}
for cid in ids_disponibles:
    lbl = mapping_circuits.get(cid, f"Circuit #{cid}").strip()
    if lbl:
        label_to_ids.setdefault(lbl, []).append(cid)

col_slug = "ref_circuit" if "ref_circuit" in df_circuits.columns else "nom_circuit"
if label_to_ids:
    tous_circuits = sorted(label_to_ids.keys())
    if not df_circuits.empty and {"id_circuit", col_slug}.issubset(df_circuits.columns):
        cibles_ids = set(
            int(x)
            for x in df_circuits.loc[
                df_circuits[col_slug].astype(str).str.strip().str.lower().isin(CIRCUITS_CIBLES_SLUGS),
                "id_circuit",
            ]
            .dropna()
            .unique()
            .tolist()
        )
        circuits_cibles = sorted(
            lbl for lbl, cids in label_to_ids.items() if any(cid in cibles_ids for cid in cids)
        ) or tous_circuits
    else:
        circuits_cibles = tous_circuits
else:
    tous_circuits = ["Monza", "Monaco", "Spa-Francorchamps", "Silverstone", "Suzuka"]
    circuits_cibles = tous_circuits

perimetre_circuits = st.sidebar.selectbox(
    "Circuits",
    options=[
        "Nos 5 circuits cibles",
        "Tous les circuits",
        "Sélection personnalisée",
    ],
    index=0,
)

if perimetre_circuits == "Nos 5 circuits cibles":
    circuits_selectionnes = circuits_cibles
elif perimetre_circuits == "Tous les circuits":
    circuits_selectionnes = tous_circuits
else:
    circuits_selectionnes = st.sidebar.multiselect(
        "Choisir les circuits",
        options=tous_circuits,
        default=circuits_cibles,
    )

ere_choisie = st.sidebar.selectbox("Ère de réglementation", options=list(ERES.keys()), index=0)

if not df_gp.empty and "id_saison" in df_gp.columns:
    annee_min = int(df_gp["id_saison"].min())
    annee_max = int(df_gp["id_saison"].max())
elif not df_laps.empty and "annee" in df_laps.columns and df_laps["annee"].notna().any():
    annee_min = int(df_laps["annee"].min())
    annee_max = int(df_laps["annee"].max())
else:
    annee_min, annee_max = 1996, 2026

if ERES[ere_choisie] is None:
    plage_defaut = (annee_min, annee_max)
else:
    plage_defaut = (
        max(annee_min, ERES[ere_choisie][0]),
        min(annee_max, ERES[ere_choisie][1]),
    )

if plage_defaut[0] > plage_defaut[1]:
    plage_defaut = (annee_min, annee_max)

annees_selectionnees = st.sidebar.slider(
    "Plage de saisons",
    min_value=annee_min,
    max_value=annee_max,
    value=plage_defaut,
)

uniquement_termines = st.sidebar.checkbox("Courses / tours validés uniquement", value=True)
exclure_tours_lents = st.sidebar.checkbox("Exclure les 2 premiers tours et le dernier tour", value=True)

# =============================================================================
# FILTRAGE DYNAMIQUE
# =============================================================================
debut, fin = annees_selectionnees
circuits_actifs = circuits_selectionnes or []
ids_circuits_actifs = [
    cid for lbl in circuits_actifs for cid in label_to_ids.get(lbl, [])
]

# Identifie les statuts correspondant à une course terminée (à défaut, codes 1 et 11–19)
if not df_status.empty and {"id_statu", "libelle_statu"}.issubset(df_status.columns):
    mask_valide = df_status["libelle_statu"].astype(str).str.match(
        r"^(Finished|\+\d+\s+Laps?)$", case=False, na=False
    )
    ids_status_valides = set(df_status.loc[mask_valide, "id_statu"].tolist()) or {1, *range(11, 20)}
else:
    ids_status_valides = {1, *range(11, 20)}

df_gp_filtre = df_gp.copy()
if not df_gp_filtre.empty:
    df_gp_filtre = df_gp_filtre[df_gp_filtre["id_saison"].between(debut, fin)]
    if perimetre_circuits != "Tous les circuits":
        if ids_circuits_actifs:
            df_gp_filtre = df_gp_filtre[df_gp_filtre["id_circuit"].isin(ids_circuits_actifs)]
        else:
            df_gp_filtre = df_gp_filtre.iloc[0:0]

# Paliers intermédiaires conservés pour alimenter l'entonnoir de filtrage
df_laps_annees = pd.DataFrame()
df_laps_circuits = pd.DataFrame()
df_laps_filtres = pd.DataFrame()

if not df_laps.empty and "annee" in df_laps.columns:
    df_laps_annees = df_laps[df_laps["annee"].between(debut, fin)]

    if perimetre_circuits == "Tous les circuits":
        df_laps_circuits = df_laps_annees
    elif ids_circuits_actifs and "id_circuit" in df_laps_annees.columns:
        df_laps_circuits = df_laps_annees[df_laps_annees["id_circuit"].isin(ids_circuits_actifs)]
    else:
        df_laps_circuits = df_laps_annees.iloc[0:0]

    if uniquement_termines and "id_statu" in df_laps_circuits.columns:
        df_laps_filtres = df_laps_circuits[df_laps_circuits["id_statu"].isin(ids_status_valides)]
    else:
        df_laps_filtres = df_laps_circuits

if perimetre_circuits == "Tous les circuits":
    nb_circuits_affiches = (
        int(df_laps_circuits["id_circuit"].nunique())
        if not df_laps_circuits.empty and "id_circuit" in df_laps_circuits.columns
        else int(df_circuits["id_circuit"].nunique()) if not df_circuits.empty else 0
    )
else:
    nb_circuits_affiches = len(circuits_actifs)

# =============================================================================
# CONTENU PRINCIPAL
# =============================================================================
_afficher_bandeau_global("Data to Survive — Vitesse & Chronos F1")

# Dictionnaire partagé entre tous les onglets
contexte = {
    "circuits": circuits_actifs,
    "nb_circuits_affiches": nb_circuits_affiches,
    "perimetre_circuits": perimetre_circuits,
    "ids_circuits": None if perimetre_circuits == "Tous les circuits" else ids_circuits_actifs,
    "ere": ere_choisie,
    "nb_eres": len(ERES) - 2,  # Exclut les deux options globales du comptage des ères
    "annees": annees_selectionnees,
    "uniquement_termines": uniquement_termines,
    "exclure_tours_lents": exclure_tours_lents,
    "df_circuits": df_circuits,
    "df_ecuries": df_ecuries,
    "df_pilotes": df_pilotes,
    "df_grand_prix": df_gp_filtre,
    "df_status": df_status,
    "df_laps": df_laps_filtres,
    "df_laps_total": df_laps,
    "df_laps_annees": df_laps_annees,
    "df_laps_circuits": df_laps_circuits,
    "df_laps_filtres": df_laps_filtres,
}


est_admin = admin._est_admin()

noms_onglets = ["Accueil", "Entonnoir", "Graphiques", "Circuits", "Écuries", "Clients"]
if est_admin:
    noms_onglets.append("Admin")

onglets = st.tabs(noms_onglets)

with onglets[0]:
    accueil.afficher(contexte)

with onglets[1]:
    entonnoir.afficher(contexte)

with onglets[2]:
    graph.afficher(contexte)

with onglets[3]:
    circuits.afficher(contexte)

with onglets[4]:
    ecuries.afficher(contexte)

with onglets[5]:
    _afficher_onglet_clients()

if est_admin:
    with onglets[6]:
        admin.afficher()