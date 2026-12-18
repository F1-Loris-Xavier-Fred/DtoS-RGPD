"""Procédures de tri RGPD de la base du projet (S51).

Groupe : …
Membres : …

Lancement (le secret est lu dans l'environnement, jamais écrit ici) :
    Windows PowerShell :  $env:SEL_PSEUDO="votre-secret" ; python scripts/tri_rgpd.py --date 2026-12-14
    macOS / Linux :       SEL_PSEUDO="votre-secret" python scripts/tri_rgpd.py --date 2026-12-14

Ce qui est déjà écrit : les paramètres, la vérification du secret, les fonctions utilitaires
(lire, ecrire_table, colonne_existe, tracer) et l'ordre d'exécution.
Ce que vous écrivez : le corps des fonctions p1_ à p6_, dans l'ordre.

Règle d'or : le script doit être rejouable. Au second passage, P1 à P5 affichent 0 ligne modifiée.
"""
import argparse
import hashlib
import hmac
import os
import re
import unicodedata
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# =====================================================================
# Règles de la PME (page 2 du brief) : à modifier ici seulement
# =====================================================================
DUREE_CLIENTS_ANS = 3   # à compter du dernier contact émanant de la personne
DUREE_JOURNAL_ANS = 1   # journaux de connexion
AGE_CONSENTEMENT = 15   # en dessous, le consentement seul n'est pas valable

# Vos motifs et listes de mots (mercredi) : testez-les sur regex101 avant
RE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", re.IGNORECASE)
RE_TEL = re.compile(r"(?<!\d)(?:\+33[\s.]?\d(?:[\s.]?\d{2}){4}|0\d(?:[\s.]?\d{2}){4})(?!\d)")
RE_IBAN = re.compile(r"\bFR\d{2}(?:[\s]?\d{4}){5}[\s]?\d{3}\b", re.IGNORECASE)

MOTS_SENSIBLES = [
    "enceinte",
    "grossesse",
    "chimiothérapie",
    "chimio",
    "diabétique",
    "diabète",
    "arrêt maladie",
    "malvoyante",
    "malvoyant",
    "ramadan",
    "shabbat",
    "syndical",
    "militant",
]
MOTS_EXCESSIFS = [
    "mauvais payeur",
    "désagréable",
    "radin",
    "pénible",
    "revendicatif",
]


# =====================================================================
# Fonctions utilitaires : déjà écrites, ne pas modifier
# =====================================================================
def charger_env():
  """Charge .env depuis <racine>/.env et <racine>/.streamlit/.env sans écraser l'environnement."""
  racine = Path(__file__).resolve().parents[1]
  for fichier in (racine / ".env", racine / ".streamlit" / ".env"):
    if not fichier.exists():
      continue
    if load_dotenv is not None:
      load_dotenv(dotenv_path=fichier, override=False)
      continue
    for ligne in fichier.read_text(encoding="utf-8").splitlines():
      ligne = ligne.strip()
      if not ligne or ligne.startswith("#") or "=" not in ligne:
        continue
      cle, valeur = ligne.split("=", 1)
      os.environ.setdefault(cle.strip(), valeur.strip().strip('"').strip("'"))


def connecter_snowflake():
  """Ouvre une connexion Snowflake à partir de <racine>/.streamlit/.env."""
  charger_env()

  obligatoires = [
      "SNOWFLAKE_ACCOUNT",
      "SNOWFLAKE_USER",
      "SNOWFLAKE_PASSWORD",
      "SNOWFLAKE_DATABASE",
      "SNOWFLAKE_SCHEMA",
  ]
  manquantes = [var for var in obligatoires if not os.environ.get(var)]
  if manquantes:
    raise RuntimeError(
        "Variables d'environnement Snowflake manquantes : "
        + ", ".join(manquantes)
    )

  return snowflake.connector.connect(
      account=os.environ["SNOWFLAKE_ACCOUNT"],
      user=os.environ["SNOWFLAKE_USER"],
      password=os.environ["SNOWFLAKE_PASSWORD"],
      role=os.environ.get("SNOWFLAKE_ROLE"),
      warehouse=os.environ.get("SNOWFLAKE_WAREHOUSE"),
      database=os.environ["SNOWFLAKE_DATABASE"],
      schema=os.environ["SNOWFLAKE_SCHEMA"],
  )


def lire(con, requete, parametres=()):
  """Exécute une requête SELECT sur Snowflake et renvoie un DataFrame."""
  with con.cursor() as cur:
    cur.execute(requete, parametres)
    colonnes = [d[0].lower() for d in cur.description]
    return pd.DataFrame(cur.fetchall(), columns=colonnes)


def ecrire_table(con, df, nom_table, overwrite=True):
  """Remplace complètement la table nom_table dans Snowflake par le contenu de df."""
  df_out = df.copy()
  df_out.columns = [c.upper() for c in df_out.columns]

  ok, _, _, _ = write_pandas(
      con,
      df_out,
      table_name=nom_table.upper(),
      overwrite=overwrite,
      auto_create_table=True,
  )
  if not ok:
    raise RuntimeError(f"Échec de l'écriture dans {nom_table}")


def colonne_existe(con, table, colonne):
    """Vrai si la colonne existe encore (utile pour rendre P2 rejouable)."""
    return colonne in lire(con, f"SELECT * FROM {table} LIMIT 0").columns


def tracer(con, procedure, nb_lignes):
  """Affiche le résultat et l'enregistre dans JOURNAL_TRI (preuve pour le DPO)."""
  horodatage = datetime.now(ZoneInfo("Europe/Paris")).isoformat(
      timespec="seconds"
  )
  with con.cursor() as cur:
    cur.execute("""
            CREATE TABLE IF NOT EXISTS JOURNAL_TRI (
                HORODATAGE TIMESTAMP_LTZ,
                PROCEDURE VARCHAR,
                LIGNES_MODIFIEES NUMBER
            )
            """)
    cur.execute(
        "INSERT INTO JOURNAL_TRI VALUES (TO_TIMESTAMP_LTZ(%s), %s, %s)",
        (horodatage, procedure, int(nb_lignes)),
    )
  print(f"  {procedure:<50} {nb_lignes:>5} ligne(s)")


def date_limite(ref, annees):
    """Date de référence moins n années, au format AAAA-MM-JJ (le 29/02 devient le 28/02)."""
    try:
        return date(ref.year - annees, ref.month, ref.day).isoformat()
    except ValueError:
        return date(ref.year - annees, ref.month, 28).isoformat()


# =====================================================================
# Vos procédures : remplacez chaque TODO, puis exécutez et commitez
# =====================================================================
def _normaliser_texte(val):
    """Supprime les accents, les espaces superflus et met en minuscules."""
    if val is None or pd.isna(val):
        return ""
    texte = unicodedata.normalize("NFKD", str(val).strip().lower())
    return "".join(c for c in texte if not unicodedata.combining(c))


def _colonnes_table(con, table):
    """Retourne l'ensemble des noms de colonnes (en minuscules) d'une table."""
    return set(lire(con, f"SELECT * FROM {table} LIMIT 0").columns)


def _est_consentement_vide(val):
    return val is None or pd.isna(val) or str(val).strip() == ""


def _est_consentement_positif(val):
    if _est_consentement_vide(val):
        return False
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in {"oui", "true", "1", "vrai", "yes"}


def _parser_date(val):
    if val is None or pd.isna(val) or str(val).strip() == "":
        return None
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, date):
        return val
    return date.fromisoformat(str(val).strip()[:10])


def _tranche_age(age):
    if age is None:
        return "Inconnue"
    if age < AGE_CONSENTEMENT:
        return f"< {AGE_CONSENTEMENT} ans"
    if age < 25:
        return f"{AGE_CONSENTEMENT}-24 ans"
    if age < 35:
        return "25-34 ans"
    if age < 45:
        return "35-44 ans"
    if age < 55:
        return "45-54 ans"
    if age < 65:
        return "55-64 ans"
    return "65 ans et +"


def _est_saisie_interdite_journal(val):
    """Détecte les mots de passe ou coordonnées saisis par erreur dans l'identifiant."""
    if val is None or pd.isna(val):
        return False
    s = str(val).strip()
    if not s or s in {"<vide>", "[mot de passe masqué]", "[saisie masquée]"}:
        return False
    if RE_TEL.search(s) or RE_IBAN.search(s):
        return True
    if RE_EMAIL.fullmatch(s):
        return False
    a_chiffre_ou_special = any(c.isdigit() or not c.isalnum() for c in s)
    a_symbole_mdp = any(c in "!@#$%^&*?*" for c in s)
    return a_symbole_mdp or (len(s) >= 8 and a_chiffre_ou_special)


def _supprimer_users_orphelins(con, user_ids):
    """Supprime les comptes USERS non applicatifs liés aux clients supprimés."""
    if not user_ids:
        return
    placeholders = ",".join(["%s"] * len(user_ids))
    with con.cursor() as cur:
        cur.execute(
            f"""
            DELETE FROM USERS
            WHERE ID_USER IN ({placeholders})
              AND LOWER(ROLE) NOT IN ('admin', 'lecteur')
              AND ID_USER NOT IN (SELECT ID_USER FROM CLIENTS WHERE ID_USER IS NOT NULL)
            """,
            tuple(user_ids),
        )


def p1_doublons(con):
    """P1 · Supprimer les fiches en double d'une même personne.

    1. Lire id_client, email et les colonnes qui vous servent à choisir la fiche à garder.
    2. Construire une clé de comparaison fiable (attention : deux personnes peuvent avoir le même nom).
    3. Trier pour que la fiche à garder arrive en premier, puis repérer les autres.
    4. Supprimer les autres fiches de la table clients.
    5. tracer(con, "P1 doublons supprimés", nombre)
    """
    cols = _colonnes_table(con, "CLIENTS")
    cols_upper = {c.upper() for c in cols}
    col_nom = "NOM_CLIENT" if "nom_client" in cols else "NOM"
    col_prenom = "PRENOM_CLIENT" if "prenom_client" in cols else "PRENOM"
    col_dob = "DATE_NAISSANCE" if "date_naissance" in cols else "NULL"

    if "email" in cols:
        requete = f"""
            SELECT ID_CLIENT, EMAIL, {col_nom} AS NOM, {col_prenom} AS PRENOM,
                   {col_dob} AS DATE_NAISSANCE, DATE_CREATION,
                   DATE_DERNIER_CONTACT, NB_ACHATS, MONTANT_TOTAL_EUR
            FROM CLIENTS
        """
        df = lire(con, requete)
    elif "id_user" in cols:
        expr_nom = f"c.{col_nom}" if col_nom in cols_upper else "NULL"
        expr_prenom = f"c.{col_prenom}" if col_prenom in cols_upper else "NULL"
        expr_dob = f"c.{col_dob}" if col_dob != "NULL" else "NULL"
        requete = f"""
            SELECT c.ID_CLIENT, u.NOM_USER AS EMAIL, {expr_nom} AS NOM,
                   {expr_prenom} AS PRENOM, {expr_dob} AS DATE_NAISSANCE,
                   c.DATE_CREATION, c.DATE_DERNIER_CONTACT,
                   c.NB_ACHATS, c.MONTANT_TOTAL_EUR, c.ID_USER
            FROM CLIENTS c
            LEFT JOIN USERS u ON c.ID_USER = u.ID_USER
        """
        df = lire(con, requete)
    else:
        cols_str = ", ".join([
            c for c in cols
            if c.lower() in [
                "id_client", col_nom.lower(), col_prenom.lower(),
                "date_creation", "date_dernier_contact", "nb_achats", "montant_total_eur",
            ]
        ])
        requete = f"SELECT {cols_str} FROM CLIENTS"
        df = lire(con, requete)
        df["email"] = None

    if df.empty:
        tracer(con, "P1 doublons supprimés", 0)
        return

    def construire_cle(row):
        email = str(row.email or "").strip().lower()
        if email:
            return f"email:{email}"
        dob = str(row.date_naissance or "").strip()[:10]
        return f"id:{_normaliser_texte(row.nom)}|{_normaliser_texte(row.prenom)}|{dob}"

    df["cle_personne"] = [construire_cle(r) for r in df.itertuples(index=False)]
    df["tri_contact"] = pd.to_datetime(df["date_dernier_contact"], errors="coerce")
    df["tri_achats"] = pd.to_numeric(df["nb_achats"], errors="coerce").fillna(0)
    df["tri_montant"] = pd.to_numeric(df["montant_total_eur"], errors="coerce").fillna(0.0)
    df["tri_creation"] = pd.to_datetime(df["date_creation"], errors="coerce")

    df = df.sort_values(
        by=["tri_contact", "tri_achats", "tri_montant", "tri_creation", "id_client"],
        ascending=[False, False, False, True, True],
        na_position="last",
    )

    masque_doublons = df.duplicated(subset=["cle_personne"], keep="first")
    df_doublons = df.loc[masque_doublons]
    nb = len(df_doublons)

    if nb > 0:
        ids = tuple(df_doublons["id_client"].tolist())
        placeholders = ",".join(["%s"] * len(ids))
        with con.cursor() as cur:
            cur.execute(
                f"DELETE FROM CLIENTS WHERE ID_CLIENT IN ({placeholders})",
                ids,
            )

        if "id_user" in df_doublons.columns:
            user_ids = [int(uid) for uid in df_doublons["id_user"].dropna().unique().tolist()]
            _supprimer_users_orphelins(con, user_ids)

    tracer(con, "P1 doublons supprimés", nb)


def p2_minimisation(con, ref):
    """P2 · Remplacer la date de naissance par une tranche d'âge et corriger les consentements.

    1. Si la colonne date_naissance n'existe plus : tracer 0 et sortir (rejouabilité).
    2. Calculer l'âge exact à la date ref, puis la tranche d'âge.
    3. Ajouter la colonne tranche_age et la remplir.
    4. Passer à 'non' les consentements des moins de AGE_CONSENTEMENT ans, et les consentements vides.
    5. Supprimer la colonne date_naissance.
    6. Tracer les deux résultats séparément.
    """
    if not colonne_existe(con, "CLIENTS", "date_naissance"):
        tracer(con, "P2 date de naissance déjà remplacée", 0)
        return

    df = lire(
        con,
        "SELECT ID_CLIENT, DATE_NAISSANCE, CONSENTEMENT_NEWSLETTER FROM CLIENTS",
    )

    if not colonne_existe(con, "CLIENTS", "tranche_age"):
        with con.cursor() as cur:
            cur.execute("ALTER TABLE CLIENTS ADD COLUMN TRANCHE_AGE VARCHAR(30)")

    est_booleen = any(isinstance(v, bool) for v in df["consentement_newsletter"].dropna())
    if not est_booleen:
        meta = lire(
            con,
            """
            SELECT DATA_TYPE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = CURRENT_SCHEMA()
              AND TABLE_NAME = 'CLIENTS'
              AND COLUMN_NAME = 'CONSENTEMENT_NEWSLETTER'
            """,
        )
        if not meta.empty and str(meta.iloc[0]["data_type"]).upper() == "BOOLEAN":
            est_booleen = True

    valeur_non = False if est_booleen else "non"

    maj_tranches = []
    maj_consentements = []

    for row in df.itertuples(index=False):
        cid = row.id_client
        dob = _parser_date(row.date_naissance)
        age = (
            ref.year - dob.year - ((ref.month, ref.day) < (dob.month, dob.day))
            if dob is not None
            else None
        )
        tranche = _tranche_age(age)
        if dob is not None:
            maj_tranches.append((tranche, cid))

        consent = row.consentement_newsletter
        if _est_consentement_vide(consent) or (
            age is not None and age < AGE_CONSENTEMENT and _est_consentement_positif(consent)
        ):
            maj_consentements.append((valeur_non, cid))

    with con.cursor() as cur:
        if maj_tranches:
            cur.executemany(
                "UPDATE CLIENTS SET TRANCHE_AGE = %s WHERE ID_CLIENT = %s",
                maj_tranches,
            )
        if maj_consentements:
            cur.executemany(
                "UPDATE CLIENTS SET CONSENTEMENT_NEWSLETTER = %s WHERE ID_CLIENT = %s",
                maj_consentements,
            )
        cur.execute("ALTER TABLE CLIENTS DROP COLUMN DATE_NAISSANCE")

    tracer(con, "P2 dates de naissance remplacées", len(maj_tranches))
    tracer(con, "P2 consentements invalides retirés", len(maj_consentements))


def p3_commentaires(con):
    """P3 · Nettoyer commentaire_conseiller.

    1. Lire les commentaires non vides.
    2. Commentaire contenant un mot de MOTS_SENSIBLES ou MOTS_EXCESSIFS : le vider.
    3. Sinon : remplacer e-mails, téléphones et IBAN par un repère ([téléphone supprimé]…).
    4. Mettre à jour uniquement les lignes qui ont changé.
    5. Tracer les commentaires vidés et les commentaires masqués séparément.
    """
    df = lire(
        con,
        """
        SELECT ID_CLIENT, COMMENTAIRE_CONSEILLER
        FROM CLIENTS
        WHERE COMMENTAIRE_CONSEILLER IS NOT NULL
          AND TRIM(COMMENTAIRE_CONSEILLER) <> ''
        """,
    )

    mots_interdits = [m.lower() for m in (MOTS_SENSIBLES + MOTS_EXCESSIFS)]
    nb_vides = 0
    nb_masques = 0
    modifications = []

    for row in df.itertuples(index=False):
        cid = row.id_client
        orig = row.commentaire_conseiller or ""
        if orig.strip() == "":
            continue
        low = orig.lower()

        if any(mot in low for mot in mots_interdits):
            modifications.append(("", cid))
            nb_vides += 1
        else:
            nouveau = RE_EMAIL.sub("[email masqué]", orig)
            nouveau = RE_TEL.sub("[téléphone masqué]", nouveau)
            nouveau = RE_IBAN.sub("[IBAN masqué]", nouveau)
            if nouveau != orig:
                modifications.append((nouveau, cid))
                nb_masques += 1

    if modifications:
        with con.cursor() as cur:
            cur.executemany(
                """
                UPDATE CLIENTS
                SET COMMENTAIRE_CONSEILLER = %s
                WHERE ID_CLIENT = %s
                """,
                modifications,
            )

    tracer(con, "P3 commentaires vidés", nb_vides)
    tracer(con, "P3 commentaires masqués", nb_masques)


def p4_inactifs(con, ref):
    """P4 · Plus aucune donnée identifiante au-delà de DUREE_CLIENTS_ANS.

    1. Calculer la date limite avec date_limite(ref, DUREE_CLIENTS_ANS).
    2. Choisir la bonne colonne de date (relisez la page 2 du brief).
    3. Copier dans une table anonyme les seules informations utiles aux statistiques.
    4. Supprimer ces fiches de la table clients.
    5. tracer(...)
    """
    limite = date_limite(ref, DUREE_CLIENTS_ANS)

    df_inactifs = lire(
        con,
        """
        SELECT *
        FROM CLIENTS
        WHERE DATE_DERNIER_CONTACT IS NOT NULL
          AND DATE_DERNIER_CONTACT < %s
        """,
        (limite,),
    )

    nb = len(df_inactifs)
    if nb > 0:
        df_agg = df_inactifs.copy()
        if "tranche_age" not in df_agg.columns:
            df_agg["tranche_age"] = "Inconnue"
        else:
            df_agg["tranche_age"] = df_agg["tranche_age"].fillna("Inconnue").astype(str)

        if "canal_acquisition" not in df_agg.columns:
            df_agg["canal_acquisition"] = "Non renseigné"
        else:
            df_agg["canal_acquisition"] = df_agg["canal_acquisition"].fillna("Non renseigné").astype(str)

        df_agg["nb_achats"] = pd.to_numeric(df_agg["nb_achats"], errors="coerce").fillna(0).astype(int)
        df_agg["montant_total_eur"] = pd.to_numeric(df_agg["montant_total_eur"], errors="coerce").fillna(0.0)

        stats = (
            df_agg.groupby(["tranche_age", "canal_acquisition"], as_index=False, dropna=False)
            .agg(
                nb_clients=("id_client", "count"),
                nb_achats=("nb_achats", "sum"),
                montant_total_eur=("montant_total_eur", "sum"),
            )
        )

        periode = f"<= {limite}"
        lignes_stats = [
            (
                periode,
                row.tranche_age,
                row.canal_acquisition,
                int(row.nb_clients),
                int(row.nb_achats),
                round(float(row.montant_total_eur), 2),
            )
            for row in stats.itertuples(index=False)
        ]

        with con.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO STATISTIQUES_ANONYMES (
                    PERIODE, TRANCHE_AGE, CANAL_ACQUISITION,
                    NB_CLIENTS, NB_ACHATS, MONTANT_TOTAL_EUR
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                lignes_stats,
            )

            ids = tuple(df_inactifs["id_client"].tolist())
            placeholders = ",".join(["%s"] * len(ids))
            cur.execute(
                f"DELETE FROM CLIENTS WHERE ID_CLIENT IN ({placeholders})",
                ids,
            )

            if "id_user" in df_inactifs.columns:
                user_ids = [int(uid) for uid in df_inactifs["id_user"].dropna().unique().tolist()]
                _supprimer_users_orphelins(con, user_ids)

    tracer(con, "P4 clients inactifs anonymisés", nb)


def p5_journal(con, ref):
    """P5 · Journal des connexions.

    1. Supprimer les événements plus anciens que DUREE_JOURNAL_ANS.
    2. Repérer les saisies qui n'auraient jamais dû être enregistrées, et les masquer.
    3. Tracer les deux résultats séparément.
    """
    limite = date_limite(ref, DUREE_JOURNAL_ANS)
    df_tables = lire(
        con,
        """
        SELECT TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_SCHEMA = CURRENT_SCHEMA()
          AND TABLE_NAME IN ('JOURNAL_CONNEXIONS', 'CONNEXIONS', 'LOGIN_LOGS')
        """,
    )
    tables_existantes = set(df_tables["table_name"].str.upper().tolist()) if not df_tables.empty else set()

    cibles = [
        ("JOURNAL_CONNEXIONS", "HORODATAGE", "IDENTIFIANT_SAISI", "ID_EVENEMENT"),
        ("CONNEXIONS", "HORODATAGE", "IDENTIFIANT_SAISI", "ID_EVENEMENT"),
        ("LOGIN_LOGS", "DATE_TENTATIVE", "NOM_USER", None),
    ]

    nb_supprimes = 0
    nb_masques = 0

    for table, col_date, col_identifiant, col_id in cibles:
        if table not in tables_existantes:
            continue

        with con.cursor() as cur:
            cur.execute(
                f"""
                DELETE FROM {table}
                WHERE TRY_TO_DATE(LEFT(CAST({col_date} AS VARCHAR), 10)) < %s
                """,
                (limite,),
            )
            nb_supprimes += cur.rowcount or 0

        if col_id is not None:
            df_logs = lire(con, f"SELECT {col_id} AS ROW_ID, {col_identifiant} AS IDENTIFIANT FROM {table}")
            a_masquer = [
                ("[mot de passe masqué]", row.row_id)
                for row in df_logs.itertuples(index=False)
                if _est_saisie_interdite_journal(row.identifiant)
            ]
            if a_masquer:
                with con.cursor() as cur:
                    cur.executemany(
                        f"UPDATE {table} SET {col_identifiant} = %s WHERE {col_id} = %s",
                        a_masquer,
                    )
                nb_masques += len(a_masquer)
        else:
            df_logs = lire(con, f"SELECT DISTINCT {col_identifiant} AS IDENTIFIANT FROM {table}")
            valeurs_a_masquer = [
                row.identifiant
                for row in df_logs.itertuples(index=False)
                if _est_saisie_interdite_journal(row.identifiant)
            ]
            if valeurs_a_masquer:
                with con.cursor() as cur:
                    for val in valeurs_a_masquer:
                        cur.execute(
                            f"UPDATE {table} SET {col_identifiant} = '[mot de passe masqué]' WHERE {col_identifiant} = %s",
                            (val,),
                        )
                        nb_masques += cur.rowcount or 0

    tracer(con, "P5 événements trop anciens supprimés", nb_supprimes)
    tracer(con, "P5 saisies masquées", nb_masques)


def p6_pseudonymisation(con, sel):
    """P6 · Recréer la table clients_analyse lue par l'application.

    1. Choisir les colonnes utiles à l'analyse ; aucune colonne directement identifiante.
    2. Remplacer l'e-mail par un pseudonyme HMAC-SHA256 calculé avec sel (voir page 6 du brief).
    3. ecrire_table(con, df, "clients_analyse")
    4. tracer(...)
    """
    cols = _colonnes_table(con, "CLIENTS")
    col_tranche = "TRANCHE_AGE" if "tranche_age" in cols else "'Inconnue' AS TRANCHE_AGE"

    if "email" in cols:
        requete = f"""
            SELECT ID_CLIENT, EMAIL, {col_tranche}, DATE_DERNIER_CONTACT,
                   NB_ACHATS, MONTANT_TOTAL_EUR, CONSENTEMENT_NEWSLETTER, CANAL_ACQUISITION
            FROM CLIENTS
        """
    elif "id_user" in cols:
        requete = f"""
            SELECT c.ID_CLIENT, u.NOM_USER AS EMAIL, c.{col_tranche},
                   c.DATE_DERNIER_CONTACT, c.NB_ACHATS, c.MONTANT_TOTAL_EUR,
                   c.CONSENTEMENT_NEWSLETTER, c.CANAL_ACQUISITION
            FROM CLIENTS c
            LEFT JOIN USERS u ON c.ID_USER = u.ID_USER
        """
    else:
        requete = f"""
            SELECT ID_CLIENT, NULL AS EMAIL, {col_tranche}, DATE_DERNIER_CONTACT,
                   NB_ACHATS, MONTANT_TOTAL_EUR, CONSENTEMENT_NEWSLETTER, CANAL_ACQUISITION
            FROM CLIENTS
        """

    df = lire(con, requete)
    cle = sel.encode("utf-8")

    def hmac_pseudo(row):
        source = str(row.email or "").strip().lower() or str(row.id_client)
        return hmac.new(cle, source.encode("utf-8"), hashlib.sha256).hexdigest()

    df_analyse = pd.DataFrame({
        "ID_CLIENT": [hmac_pseudo(r) for r in df.itertuples(index=False)],
        "TRANCHE_AGE": df["tranche_age"].fillna("Inconnue").astype(str),
        "DATE_DERNIER_CONTACT": df["date_dernier_contact"],
        "NB_ACHATS": pd.to_numeric(df["nb_achats"], errors="coerce").fillna(0).astype(int),
        "MONTANT_TOTAL_EUR": pd.to_numeric(df["montant_total_eur"], errors="coerce").fillna(0.0).round(2),
        "CONSENTEMENT_NEWSLETTER": [_est_consentement_positif(v) for v in df["consentement_newsletter"]],
        "CANAL_ACQUISITION": df["canal_acquisition"],
    }).drop_duplicates(subset=["ID_CLIENT"], keep="first")

    ecrire_table(con, df_analyse, "CLIENTS_ANALYSE")
    tracer(con, "P6 table clients_analyse recréée", len(df_analyse))


# =====================================================================
# Exécution : déjà écrit
# =====================================================================
def main():
    parser = argparse.ArgumentParser(description="Procédures de tri RGPD")
    parser.add_argument("--date", required=True, help="date de référence AAAA-MM-JJ")
    args = parser.parse_args()

    charger_env()
    sel = os.environ.get("SEL_PSEUDO")
    if not sel:
        raise SystemExit("Secret SEL_PSEUDO absent de l'environnement : arrêt sans rien modifier.")
    ref = date.fromisoformat(args.date)

    con = connecter_snowflake()

    try:
        print(f"Tri RGPD au {ref} sur Snowflake ({con.database}.{con.schema})")
        p1_doublons(con)
        p2_minimisation(con, ref)
        p3_commentaires(con)
        p4_inactifs(con, ref)
        p5_journal(con, ref)
        p6_pseudonymisation(con, sel)
        con.commit()
    except Exception:
        con.rollback()
        print("Erreur : aucune modification enregistrée.")
        raise
    finally:
        con.close()


if __name__ == "__main__":
    main()
