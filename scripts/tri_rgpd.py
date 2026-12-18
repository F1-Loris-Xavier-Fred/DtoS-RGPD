"""Procédures de tri RGPD de la base du projet (S51).

Groupe : …
Membres : …

Lancement (le secret est lu dans l'environnement, jamais écrit ici) :
    Windows PowerShell :  $env:SEL_PSEUDO="votre-secret" ; python scripts/tri_rgpd.py --base donnees/projet.db --date 2026-12-14
    macOS / Linux :       SEL_PSEUDO="votre-secret" python scripts/tri_rgpd.py --base donnees/projet.db --date 2026-12-14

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
import sqlite3
from datetime import date, datetime

import pandas as pd
from pathlib import Path
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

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
  """Charge .env depuis <racine>/.streamlit/.env sans écraser l'environnement."""
  racine = Path(__file__).resolve().parents[1]
  chemin_env = racine / ".streamlit" / ".env"
  fichier = Path(chemin_env)

  if load_dotenv is not None:
    load_dotenv(dotenv_path=fichier, override=False)
    return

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
      overwrite=True,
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
def p1_doublons(con):
    """P1 · Supprimer les fiches en double d'une même personne.

    1. Lire id_client, email et les colonnes qui vous servent à choisir la fiche à garder.
    2. Construire une clé de comparaison fiable (attention : deux personnes peuvent avoir le même nom).
    3. Trier pour que la fiche à garder arrive en premier, puis repérer les autres.
    4. Supprimer les autres fiches de la table clients.
    5. tracer(con, "P1 doublons supprimés", nombre)
    """
    nb = 0
    # TODO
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
    if not colonne_existe(con, "clients", "date_naissance"):
        tracer(con, "P2 date de naissance déjà remplacée", 0)
        return
    # TODO
    tracer(con, "P2 dates de naissance remplacées", 0)
    tracer(con, "P2 consentements invalides retirés", 0)


def p3_commentaires(con):
    """P3 · Nettoyer commentaire_conseiller.

    1. Lire les commentaires non vides.
    2. Commentaire contenant un mot de MOTS_SENSIBLES ou MOTS_EXCESSIFS : le vider.
    3. Sinon : remplacer e-mails, téléphones et IBAN par un repère ([téléphone supprimé]…).
    4. Mettre à jour uniquement les lignes qui ont changé.
    5. Tracer les commentaires vidés et les commentaires masqués séparément.
    """
    df = lire(con,"SELECT ID_CLIENT, COMMENTAIRE_CONSEILLER FROM CLIENTS",)

    mots_interdits = [m.lower() for m in (MOTS_SENSIBLES + MOTS_EXCESSIFS)]
    nb_vides = 0
    nb_masques = 0
    modifications = {}
    
    for row in df.itertuples(index=False):
        cid = row.id_client
        orig = row.commentaire_conseiller or ""
        if orig.strip() == "":
            continue
        low = orig.lower()

        if any(mot in low for mot in mots_interdits):
            modifications[cid] = ""
            nb_vides += 1
        else:
            nouveau = RE_EMAIL.sub("[email masqué]", orig)
            nouveau = RE_TEL.sub("[téléphone masqué]", nouveau)
            nouveau = RE_IBAN.sub("[IBAN masqué]", nouveau)
            if nouveau != orig:
                modifications[cid] = nouveau
                nb_masques += 1

    if modifications:
        with con.cursor() as cur:
            for cid, val in modifications.items():
                cur.execute(
                    """
                    UPDATE CLIENTS
                    SET COMMENTAIRE_CONSEILLER = %s
                    WHERE ID_CLIENT = %s
                    """,
                    (val, cid),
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
        cols_stats = [
            c
            for c in [
                "date_dernier_contact",
                "nb_achats",
                "montant_total_eur",
                "canal_acquisition",
                "tranche_age",
            ]
            if c in df_inactifs.columns
        ]
        df_stats = df_inactifs[cols_stats].copy()
        df_stats["date_limite_ref"] = limite

        # Table anonyme de statistiques (sans identifiants directs)
        ecrire_table(con, df_stats, "STATISTIQUES_ANONYMES", overwrite=False)

        # Suppression des fiches inactives de la table CLIENTS
        ids = tuple(df_inactifs["id_client"].tolist())
        placeholders = ",".join(["%s"] * len(ids))
        with con.cursor() as cur:
            cur.execute(
                f"DELETE FROM CLIENTS WHERE ID_CLIENT IN ({placeholders})",
                ids,
            )

    tracer(con, "P4 clients inactifs anonymisés", nb)


def p5_journal(con, ref):
    """P5 · Journal des connexions.

    1. Supprimer les événements plus anciens que DUREE_JOURNAL_ANS.
    2. Repérer les saisies qui n'auraient jamais dû être enregistrées, et les masquer.
    3. Tracer les deux résultats séparément.
    """
    # TODO
    tracer(con, "P5 événements trop anciens supprimés", 0)
    tracer(con, "P5 saisies masquées", 0)


def p6_pseudonymisation(con, sel):
    """P6 · Recréer la table clients_analyse lue par l'application.

    1. Choisir les colonnes utiles à l'analyse ; aucune colonne directement identifiante.
    2. Remplacer l'e-mail par un pseudonyme HMAC-SHA256 calculé avec sel (voir page 6 du brief).
    3. ecrire_table(con, df, "clients_analyse")
    4. tracer(...)
    """
    # TODO
    tracer(con, "P6 table clients_analyse recréée", 0)


# =====================================================================
# Exécution : déjà écrit
# =====================================================================
def main():
    parser = argparse.ArgumentParser(description="Procédures de tri RGPD")
    parser.add_argument("--date", required=True, help="date de référence AAAA-MM-JJ")
    args = parser.parse_args()

    sel = os.environ.get("SEL_PSEUDO")
    if not sel:
        raise SystemExit("Secret SEL_PSEUDO absent de l'environnement : arrêt sans rien modifier.")
    ref = date.fromisoformat(args.date)

    con = connecter_snowflake()

    try:
        print(f"Tri RGPD au {ref} sur {args.base}")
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
