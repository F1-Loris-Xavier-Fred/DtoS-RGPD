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
RE_EMAIL = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    re.IGNORECASE,
)
RE_TEL = re.compile(
    r"(?:\+33[\s.-]*[1-9]|0[1-9])(?:[\s.-]*\d){8}",
)
RE_IBAN = re.compile(r"\bFR\d{2}(?:[\s.-]*[0-9A-Z]){11,30}\b", re.IGNORECASE)
MOTS_SENSIBLES = [
    "sante", "maladie", "handicap", "enceinte", "grossesse",
    "religion", "origine", "syndicat", "politique", "orientation",
]
MOTS_EXCESSIFS = [
    "idiot", "incompetent", "arrogant", "menteur", "difficile",
]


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
    exists = con.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (table,),
    ).fetchone()
    if not exists:
        return False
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


def charger_sources(con, crm_csv, journal_csv):
    """Charge les CSV uniquement si les tables locales sont absentes."""
    if not colonne_existe(con, "clients", "id_client"):
        crm = pd.read_csv(crm_csv, sep=";", dtype=str)
        crm = crm.rename(columns={
            "nom": "nom_client",
            "prenom": "prenom_client",
        })

        crm["civilite"] = crm["civilite"].replace("", None)
        crm["telephone"] = crm["telephone"].replace("", None)
        for colonne in (
            "date_naissance",
            "date_creation",
            "date_dernier_achat",
            "date_dernier_contact",
        ):
            crm[colonne] = pd.to_datetime(crm[colonne], errors="coerce").dt.strftime("%Y-%m-%d")

        crm["nb_achats"] = pd.to_numeric(crm["nb_achats"], errors="coerce").fillna(0).astype(int)
        crm["montant_total_eur"] = pd.to_numeric(
            crm["montant_total_eur"].str.replace(",", ".", regex=False),
            errors="coerce",
        ).fillna(0.0)

        crm["consentement_newsletter"] = (
            crm["consentement_newsletter"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["oui", "yes", "true", "1"])
        )

        mails = crm["email"].fillna("").astype(str).str.strip().str.lower()
        utilisateurs = pd.DataFrame({
            "id_utilisateur": range(1, len(crm) + 1),
            "mail_user": mails,
            "mdp_user_hash": "",
            "role_user": "lecteur",
        })
        crm["id_utilisateur"] = range(1, len(crm) + 1)

        crm["id_adresse"] = range(1, len(crm) + 1)
        crm["commentaire_conseiller"] = crm["commentaire_conseiller"].replace("", None)

        con.execute("""
            CREATE TABLE IF NOT EXISTS utilisateurs (
                id_utilisateur INTEGER PRIMARY KEY,
                mail_user TEXT UNIQUE NOT NULL,
                mdp_user_hash TEXT NOT NULL,
                role_user TEXT NOT NULL
            )
        """)
        utilisateurs.to_sql("utilisateurs", con, if_exists="replace", index=False)

        colonnes_clients = [
            "id_client", "civilite", "nom_client", "prenom_client",
            "date_naissance", "telephone", "date_creation",
            "date_dernier_achat", "date_dernier_contact", "nb_achats",
            "montant_total_eur", "consentement_newsletter",
            "canal_acquisition", "id_adresse", "id_utilisateur",
            "commentaire_conseiller",
        ]
        crm[colonnes_clients].to_sql("clients", con, if_exists="replace", index=False)

    if not colonne_existe(con, "journal_connexions", "id_evenement"):
        journal = pd.read_csv(journal_csv, sep=";", dtype=str)
        journal.to_sql("journal_connexions", con, if_exists="replace", index=False)


def exporter_gold(con, dossier):
    from pathlib import Path

    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)

    exports = [
        ("clients", "crm_clients_nettoye.csv"),
        ("utilisateurs", "utilisateurs.csv"),
        ("journal_connexions", "journal_connexions_nettoye.csv"),
        ("clients_analyse", "clients_analyse.csv"),
        ("statistiques_anonymes", "statistiques_anonymes.csv"),
    ]

    for table, nom_fichier in exports:
        if table in [
            row[0]
            for row in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        ]:
            df = lire(con, f"SELECT * FROM {table}")
            df.to_csv(dossier / nom_fichier, sep=";", index=False)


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
    df = lire(con, "SELECT * FROM clients")
    if "id_client" not in df.columns:
        tracer(con, "P1 doublons supprimés", 0)
        return

    colonnes = set(df.columns)
    if "id_utilisateur" in colonnes and "mail_user" in lire(
        con, "SELECT * FROM utilisateurs LIMIT 0"
    ).columns:
        utilisateurs = lire(con, "SELECT id_utilisateur, mail_user FROM utilisateurs")
        df = df.merge(utilisateurs, on="id_utilisateur", how="left")
        cle = df["mail_user"].fillna("").astype(str).str.strip().str.lower()
    else:
        cle = pd.Series("", index=df.index)

    fallback = (
        df["nom_client"].fillna("").astype(str).str.strip().str.lower()
        + "|"
        + df["prenom_client"].fillna("").astype(str).str.strip().str.lower()
    )
    if "date_naissance" in df.columns:
        fallback += "|" + df["date_naissance"].fillna("").astype(str)

    df["_cle"] = cle.where(cle.ne(""), fallback)
    df["_gardee"] = ~df.duplicated("_cle", keep="first")
    doublons = df.loc[~df["_gardee"], "id_client"].tolist()

    for id_client in doublons:
        con.execute("DELETE FROM clients WHERE id_client = ?", (id_client,))

    nb = len(doublons)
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
    df = lire(con, "SELECT * FROM clients")
    naissances = pd.to_datetime(df["date_naissance"], errors="coerce")

    ages = ref.year - naissances.dt.year
    anniversaire = (
        (naissances.dt.month > ref.month)
        | ((naissances.dt.month == ref.month) & (naissances.dt.day > ref.day))
    )
    ages = (ages - anniversaire).clip(lower=0)

    def tranche(age):
        if pd.isna(age):
            return None
        age = int(age)
        if age < 15:
            return "0-14"
        if age < 25:
            return "15-24"
        if age < 35:
            return "25-34"
        if age < 45:
            return "35-44"
        if age < 55:
            return "45-54"
        if age < 65:
            return "55-64"
        return "65+"

    consentement = df["consentement_newsletter"].fillna("").astype(str).str.strip().str.lower()
    valide = consentement.isin(["oui", "yes", "true", "1", "true"])
    invalide = (ages < AGE_CONSENTEMENT) | ~valide
    nb_consentements = int(invalide.sum())

    tranches = pd.DataFrame({
        "id_client": df["id_client"],
        "tranche_age": ages.map(tranche),
    })
    con.execute("DROP TABLE IF EXISTS _tranches_age")
    tranches.to_sql("_tranches_age", con, if_exists="replace", index=False)

    df["consentement_newsletter"] = ~invalide
    df = df.drop(columns=["date_naissance"])
    ecrire_table(con, df, "clients")

    tracer(con, "P2 dates de naissance remplacées", int(df["id_client"].notna().sum()))
    tracer(con, "P2 consentements invalides retirés", nb_consentements)


def p3_commentaires(con):
    """P3 · Nettoyer commentaire_conseiller.

    1. Lire les commentaires non vides.
    2. Commentaire contenant un mot de MOTS_SENSIBLES ou MOTS_EXCESSIFS : le vider.
    3. Sinon : remplacer e-mails, téléphones et IBAN par un repère ([téléphone supprimé]…).
    4. Mettre à jour uniquement les lignes qui ont changé.
    5. Tracer les commentaires vidés et les commentaires masqués séparément.
    """
    if not colonne_existe(con, "clients", "commentaire_conseiller"):
        tracer(con, "P3 commentaires vidés", 0)
        tracer(con, "P3 commentaires masqués", 0)
        return

    df = lire(con, "SELECT id_client, commentaire_conseiller FROM clients")
    anciens = df["commentaire_conseiller"].fillna("").astype(str)
    mots = [mot.lower() for mot in MOTS_SENSIBLES + MOTS_EXCESSIFS]
    contient_mot = anciens.str.lower().apply(
        lambda texte: any(mot in texte for mot in mots)
    )

    nettoyes = anciens.mask(contient_mot, "")
    nettoyes = nettoyes.str.replace(RE_EMAIL, "[e-mail supprimé]", regex=True)
    nettoyes = nettoyes.str.replace(RE_TEL, "[téléphone supprimé]", regex=True)
    nettoyes = nettoyes.str.replace(RE_IBAN, "[IBAN supprimé]", regex=True)

    nb_vides = int((anciens.ne("") & contient_mot).sum())
    nb_masques = int((anciens.ne(nettoyes) & ~contient_mot).sum())

    for id_client, ancien, nouveau in zip(df["id_client"], anciens, nettoyes):
        if ancien != nouveau:
            con.execute(
                "UPDATE clients SET commentaire_conseiller = ? WHERE id_client = ?",
                (nouveau if nouveau else None, id_client),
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
    if not colonne_existe(con, "clients", "date_dernier_contact"):
        tracer(con, "P4 clients inactifs anonymisés", 0)
        return

    limite = date_limite(ref, DUREE_CLIENTS_ANS)
    clients = lire(con, "SELECT * FROM clients")
    dates = pd.to_datetime(clients["date_dernier_contact"], errors="coerce")
    inactifs = clients[
        dates.notna()
        & (dates.dt.strftime("%Y-%m-%d") < limite)
    ].copy()
    nb = len(inactifs)

    if nb:
        if "tranche_age" not in inactifs.columns:
            try:
                tranches = lire(con, "SELECT * FROM _tranches_age")
                inactifs = inactifs.merge(tranches, on="id_client", how="left")
            except Exception:
                inactifs["tranche_age"] = None

        agregats = (
            inactifs
            .assign(tranche_age=inactifs["tranche_age"].fillna("inconnu"))
            .groupby(["tranche_age", "canal_acquisition"], dropna=False)
            .agg(
                nb_clients=("id_client", "count"),
                nb_achats=("nb_achats", "sum"),
                montant_total_eur=("montant_total_eur", "sum"),
            )
            .reset_index()
        )

        con.execute("""
            CREATE TABLE IF NOT EXISTS statistiques_anonymes (
                id_statistique INTEGER PRIMARY KEY AUTOINCREMENT,
                periode TEXT,
                tranche_age TEXT,
                canal_acquisition TEXT,
                nb_clients INTEGER NOT NULL,
                nb_achats INTEGER NOT NULL,
                montant_total_eur REAL NOT NULL
            )
        """)

        for _, ligne in agregats.iterrows():
            con.execute("""
                INSERT INTO statistiques_anonymes (
                    periode, tranche_age, canal_acquisition,
                    nb_clients, nb_achats, montant_total_eur
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (
                "avant-" + limite,
                ligne["tranche_age"],
                None if pd.isna(ligne["canal_acquisition"]) else ligne["canal_acquisition"],
                int(ligne["nb_clients"]),
                int(ligne["nb_achats"]),
                round(float(ligne["montant_total_eur"]), 2),
            ))

        for id_client in inactifs["id_client"]:
            ligne = clients.loc[clients["id_client"].eq(id_client)]
            if "id_utilisateur" in ligne.columns:
                for id_utilisateur in ligne["id_utilisateur"].dropna():
                    con.execute(
                        "DELETE FROM utilisateurs WHERE id_utilisateur = ?",
                        (int(id_utilisateur),),
                    )
            con.execute("DELETE FROM clients WHERE id_client = ?", (id_client,))

    tracer(con, "P4 clients inactifs anonymisés", nb)


def p5_journal(con, ref):
    """P5 · Journal des connexions.

    1. Supprimer les événements plus anciens que DUREE_JOURNAL_ANS.
    2. Repérer les saisies qui n'auraient jamais dû être enregistrées, et les masquer.
    3. Tracer les deux résultats séparément.
    """
    table = None
    for nom in ("journal_connexions", "connexions"):
        if colonne_existe(con, nom, "horodatage"):
            table = nom
            break

    if table is None:
        tracer(con, "P5 événements trop anciens supprimés", 0)
        tracer(con, "P5 saisies masquées", 0)
        return

    limite = date_limite(ref, DUREE_JOURNAL_ANS)
    df = lire(con, f"SELECT * FROM {table}")
    horodatages = pd.to_datetime(df["horodatage"], errors="coerce")
    anciens = horodatages.notna() & (
        horodatages.dt.strftime("%Y-%m-%d") < limite
    )
    nb_supprimes = int(anciens.sum())
    df = df.loc[~anciens].copy()

    if "identifiant_saisi" in df.columns:
        saisies = df["identifiant_saisi"].fillna("").astype(str)
        masquees = saisies.str.replace(RE_EMAIL, "[e-mail supprimé]", regex=True)
        masquees = masquees.str.replace(RE_TEL, "[téléphone supprimé]", regex=True)
        nb_masquees = int((saisies != masquees).sum())
        df["identifiant_saisi"] = masquees
    else:
        nb_masquees = 0

    ecrire_table(con, df, table)
    tracer(con, "P5 événements trop anciens supprimés", nb_supprimes)
    tracer(con, "P5 saisies masquées", nb_masquees)


def p6_pseudonymisation(con, sel):
    """P6 · Recréer la table clients_analyse lue par l'application.

    1. Choisir les colonnes utiles à l'analyse ; aucune colonne directement identifiante.
    2. Remplacer l'e-mail par un pseudonyme HMAC-SHA256 calculé avec sel (voir page 6 du brief).
    3. ecrire_table(con, df, "clients_analyse")
    4. tracer(...)
    """
    if not colonne_existe(con, "utilisateurs", "mail_user"):
        raise RuntimeError("La colonne utilisateurs.mail_user est obligatoire.")

    clients = lire(con, "SELECT * FROM clients")
    utilisateurs = lire(con, "SELECT id_utilisateur, mail_user FROM utilisateurs")
    df = clients.merge(utilisateurs, on="id_utilisateur", how="left")

    if "tranche_age" not in df.columns:
        try:
            tranches = lire(con, "SELECT * FROM _tranches_age")
            df = df.merge(tranches, on="id_client", how="left")
        except Exception:
            df["tranche_age"] = None

    df = df[df["mail_user"].fillna("").astype(str).str.strip().ne("")].copy()
    df["id_client"] = (
        df["mail_user"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
        .apply(
            lambda mail: hmac.new(
                sel.encode(),
                mail.encode(),
                hashlib.sha256,
            ).hexdigest()
        )
    )

    colonnes = [
        "id_client",
        "tranche_age",
        "date_dernier_contact",
        "nb_achats",
        "montant_total_eur",
        "consentement_newsletter",
        "canal_acquisition",
    ]
    for colonne in colonnes:
        if colonne not in df.columns:
            df[colonne] = None

    analyse = df[colonnes].drop_duplicates("id_client")
    ecrire_table(con, analyse, "clients_analyse")

    tracer(con, "P6 table clients_analyse recréée", len(analyse))


# =====================================================================
# Exécution : déjà écrit
# =====================================================================
def main():
    parser = argparse.ArgumentParser(description="Procédures de tri RGPD")
    parser.add_argument("--base", required=True, help="chemin de la base SQLite")
    parser.add_argument("--date", required=True, help="date de référence AAAA-MM-JJ")
    parser.add_argument(
        "--crm",
        default="data/02_silver/crm_clients.csv",
        help="CSV CRM source",
    )
    parser.add_argument(
        "--journal",
        default="data/02_silver/journal_connexions.csv",
        help="CSV journal source",
    )
    parser.add_argument(
        "--export-dir",
        default="data/03_gold",
        help="dossier des CSV nettoyés",
    )
    args = parser.parse_args()

    sel = os.environ.get("SEL_PSEUDO")
    if not sel:
        raise SystemExit("Secret SEL_PSEUDO absent de l'environnement : arrêt sans rien modifier.")
    ref = date.fromisoformat(args.date)

    con = sqlite3.connect(args.base)
    # DuckDB : remplacez la ligne ci-dessus par
    #   import duckdb ; con = duckdb.connect(args.base) ; con.begin()
    try:
        charger_sources(con, args.crm, args.journal)
        print(f"Tri RGPD au {ref} sur {args.base}")
        p1_doublons(con)
        p2_minimisation(con, ref)
        p3_commentaires(con)
        p4_inactifs(con, ref)
        p5_journal(con, ref)
        p6_pseudonymisation(con, sel)
        exporter_gold(con, args.export_dir)
        con.commit()
    except Exception:
        con.rollback()
        print("Erreur : aucune modification enregistrée.")
        raise
    finally:
        con.close()


if __name__ == "__main__":
    main()
