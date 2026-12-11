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

# =====================================================================
# Règles de la PME (page 2 du brief) : à modifier ici seulement
# =====================================================================
DUREE_CLIENTS_ANS = 3   # à compter du dernier contact émanant de la personne
DUREE_JOURNAL_ANS = 1   # journaux de connexion
AGE_CONSENTEMENT = 15   # en dessous, le consentement seul n'est pas valable

# Vos motifs et listes de mots (mercredi) : testez-les sur regex101 avant
RE_EMAIL = re.compile(r"…")        # TODO
RE_TEL = re.compile(r"…")          # TODO : tous les formats présents dans le fichier
RE_IBAN = re.compile(r"…")         # TODO
MOTS_SENSIBLES = []                # TODO : construits en lisant les commentaires
MOTS_EXCESSIFS = []                # TODO


# =====================================================================
# Fonctions utilitaires : déjà écrites, ne pas modifier
# =====================================================================
def lire(con, requete, parametres=()):
    """Exécute une requête SELECT et renvoie un DataFrame (marche avec sqlite3 et duckdb)."""
    cur = con.execute(requete, parametres)
    colonnes = [d[0] for d in cur.description]
    return pd.DataFrame(cur.fetchall(), columns=colonnes)


def ecrire_table(con, df, nom_table):
    """Remplace complètement la table nom_table par le contenu de df."""
    if isinstance(con, sqlite3.Connection):
        df.to_sql(nom_table, con, if_exists="replace", index=False)
    else:  # duckdb
        con.register("df_temp", df)
        con.execute(f"CREATE OR REPLACE TABLE {nom_table} AS SELECT * FROM df_temp")
        con.unregister("df_temp")


def colonne_existe(con, table, colonne):
    """Vrai si la colonne existe encore (utile pour rendre P2 rejouable)."""
    return colonne in lire(con, f"SELECT * FROM {table} LIMIT 0").columns


def tracer(con, procedure, nb_lignes):
    """Affiche le résultat et l'enregistre dans la table journal_tri (preuve pour le DPO)."""
    con.execute("CREATE TABLE IF NOT EXISTS journal_tri (horodatage TEXT, procedure TEXT, lignes_modifiees INTEGER)")
    con.execute("INSERT INTO journal_tri VALUES (?, ?, ?)",
                (datetime.now().isoformat(timespec="seconds"), procedure, int(nb_lignes)))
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
    # TODO
    tracer(con, "P3 commentaires vidés", 0)
    tracer(con, "P3 commentaires masqués", 0)


def p4_inactifs(con, ref):
    """P4 · Plus aucune donnée identifiante au-delà de DUREE_CLIENTS_ANS.

    1. Calculer la date limite avec date_limite(ref, DUREE_CLIENTS_ANS).
    2. Choisir la bonne colonne de date (relisez la page 2 du brief).
    3. Copier dans une table anonyme les seules informations utiles aux statistiques.
    4. Supprimer ces fiches de la table clients.
    5. tracer(...)
    """
    # TODO
    tracer(con, "P4 clients inactifs anonymisés", 0)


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
    parser.add_argument("--base", required=True, help="chemin de la base SQLite")
    parser.add_argument("--date", required=True, help="date de référence AAAA-MM-JJ")
    args = parser.parse_args()

    sel = os.environ.get("SEL_PSEUDO")
    if not sel:
        raise SystemExit("Secret SEL_PSEUDO absent de l'environnement : arrêt sans rien modifier.")
    ref = date.fromisoformat(args.date)

    con = sqlite3.connect(args.base)
    # DuckDB : remplacez la ligne ci-dessus par
    #   import duckdb ; con = duckdb.connect(args.base) ; con.begin()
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
