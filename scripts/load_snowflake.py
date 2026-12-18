import os
from pathlib import Path
import tomllib
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

RACINE = Path(__file__).resolve().parents[1]


def charger_credentials_snowflake():
    """Lit les accès Snowflake depuis .streamlit/secrets.toml ou .streamlit/.env."""
    secrets_path = RACINE / ".streamlit" / "secrets.toml"
    if secrets_path.exists():
        with open(secrets_path, "rb") as f:
            return tomllib.load(f)["connections"]["snowflake"]

    env_path = RACINE / ".streamlit" / ".env"
    if not env_path.exists():
        raise FileNotFoundError(
            "Ni .streamlit/secrets.toml ni .streamlit/.env n'ont été trouvés."
        )

    for ligne in env_path.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#") or "=" not in ligne:
            continue
        cle, valeur = ligne.split("=", 1)
        os.environ.setdefault(cle.strip(), valeur.strip().strip('"').strip("'"))

    return {
        "account": os.environ["SNOWFLAKE_ACCOUNT"],
        "user": os.environ["SNOWFLAKE_USER"],
        "password": os.environ["SNOWFLAKE_PASSWORD"],
        "role": os.environ.get("SNOWFLAKE_ROLE"),
        "warehouse": os.environ.get("SNOWFLAKE_WAREHOUSE"),
        "database": os.environ["SNOWFLAKE_DATABASE"],
        "schema": os.environ["SNOWFLAKE_SCHEMA"],
    }


def charger_tables_gold_f1(conn):
    """Charge les neuf tables Gold F1 depuis data/03_gold/."""
    fichiers_tables = [
        ("PAYS", RACINE / "data/03_gold/pays.csv"),
        ("REGLEMENTATIONS", RACINE / "data/03_gold/reglementations.csv"),
        ("STATUS", RACINE / "data/03_gold/status.csv"),
        ("CIRCUITS", RACINE / "data/03_gold/circuits.csv"),
        ("PILOTES", RACINE / "data/03_gold/pilotes.csv"),
        ("ECURIES", RACINE / "data/03_gold/ecuries.csv"),
        ("SAISONS", RACINE / "data/03_gold/saisons.csv"),
        ("GRAND_PRIX", RACINE / "data/03_gold/grand_prix.csv"),
        ("RESULTATS_LAPS", RACINE / "data/03_gold/resultats_laps.csv"),
    ]

    for nom_table, chemin_csv in fichiers_tables:
        df = pd.read_csv(chemin_csv, keep_default_na=False)
        df = df.replace("", None)
        df.columns = [c.upper() for c in df.columns]

        if nom_table == "RESULTATS_LAPS" and "LAP_TIME" in df.columns:
            def normaliser_temps(val):
                """Convertit les temps M:SS.fff au format HH:MM:SS.fff pour Snowflake."""
                if pd.isna(val) or val is None:
                    return None
                s = str(val).strip()
                if s.count(":") == 1:
                    return f"00:{s}"
                return s

            df["LAP_TIME"] = df["LAP_TIME"].apply(normaliser_temps)

        success, _, nrows, _ = write_pandas(
            conn,
            df,
            table_name=nom_table,
            auto_create_table=False,
            overwrite=True,
        )
        if not success:
            raise RuntimeError(f"Échec du chargement de {nom_table}")
        print(f"Table {nom_table} chargée : {nrows} lignes.")


def _parser_consentement(val):
    s = str(val).strip().lower()
    if s == "oui":
        return True
    if s == "non":
        return False
    return pd.NA


def charger_crm_et_connexions(conn):
    """Charge le CRM normalisé (VILLES, RUES, ADRESSES, USERS clients, CLIENTS) et CONNEXIONS."""
    crm_path = RACINE / "data/02_silver/crm_clients.csv"
    df_crm = pd.read_csv(crm_path, sep=";", dtype=str, keep_default_na=False)

    df_crm["ville_norm"] = df_crm["ville"].str.strip()
    df_crm["cp_norm"] = df_crm["code_postal"].str.strip().str.zfill(5)
    df_crm["email_norm"] = df_crm["email"].str.strip().str.lower()

    # Découpe "<numéro> <nom de rue>"
    split_adr = df_crm["adresse"].str.strip().str.split(" ", n=1, expand=True)
    df_crm["num_adresse"] = split_adr[0].fillna("").str.strip()
    df_crm["nom_rue"] = split_adr[1].fillna("").str.strip()

    # 1. VILLES
    villes = (
        df_crm[["ville_norm", "cp_norm"]]
        .drop_duplicates()
        .sort_values(["cp_norm", "ville_norm"])
        .reset_index(drop=True)
    )
    villes["ID_VILLE"] = range(1, len(villes) + 1)
    df_villes = villes.rename(columns={"ville_norm": "NOM_VILLE", "cp_norm": "CODE_POSTAL"})[
        ["ID_VILLE", "NOM_VILLE", "CODE_POSTAL"]
    ]
    df_crm = df_crm.merge(villes, on=["ville_norm", "cp_norm"], how="left")

    # 2. RUES
    rues = (
        df_crm[["nom_rue", "ID_VILLE"]]
        .drop_duplicates()
        .sort_values(["ID_VILLE", "nom_rue"])
        .reset_index(drop=True)
    )
    rues["ID_RUE"] = range(1, len(rues) + 1)
    df_rues = rues.rename(columns={"nom_rue": "NOM_RUE"})[["ID_RUE", "NOM_RUE", "ID_VILLE"]]
    df_crm = df_crm.merge(rues, on=["nom_rue", "ID_VILLE"], how="left")

    # 3. ADRESSES
    adresses = (
        df_crm[["num_adresse", "ID_RUE"]]
        .drop_duplicates()
        .sort_values(["ID_RUE", "num_adresse"])
        .reset_index(drop=True)
    )
    adresses["ID_ADRESSE"] = range(1, len(adresses) + 1)
    df_adresses = adresses.rename(columns={"num_adresse": "NUM_ADRESSE"})[
        ["ID_ADRESSE", "NUM_ADRESSE", "ID_RUE"]
    ]
    df_crm = df_crm.merge(adresses, on=["num_adresse", "ID_RUE"], how="left")

    for nom_table, df_out in [
        ("VILLES", df_villes),
        ("RUES", df_rues),
        ("ADRESSES", df_adresses),
    ]:
        ok, _, nrows, _ = write_pandas(
            conn,
            df_out,
            table_name=nom_table,
            auto_create_table=False,
            overwrite=True,
        )
        if not ok:
            raise RuntimeError(f"Échec du chargement de {nom_table}")
        print(f"Table {nom_table} chargée : {nrows} lignes.")

    # 4. USERS (conservation des comptes applicatifs admin/lecteur + insertion des comptes clients)
    with conn.cursor() as cur:
        cur.execute("DELETE FROM USERS WHERE LOWER(ROLE) NOT IN ('admin', 'lecteur')")
        cur.execute("SELECT LOWER(NOM_USER) FROM USERS")
        existants = {row[0] for row in cur.fetchall()}

        nouveaux_emails = sorted(set(df_crm["email_norm"]) - existants)
        if nouveaux_emails:
            cur.executemany(
                "INSERT INTO USERS (NOM_USER, MDP_USER, ROLE) VALUES (%s, %s, %s)",
                [(em, "!DISABLED!", "client") for em in nouveaux_emails],
            )

        cur.execute("SELECT ID_USER, LOWER(NOM_USER) FROM USERS")
        map_users = {row[1]: int(row[0]) for row in cur.fetchall()}

        # Réinitialise le schéma de CLIENTS au format brut si P2 a déjà tourné avant un rechargement
        cur.execute("ALTER TABLE CLIENTS ADD COLUMN IF NOT EXISTS DATE_NAISSANCE DATE")
        cur.execute("ALTER TABLE CLIENTS DROP COLUMN IF EXISTS TRANCHE_AGE")

    df_crm["ID_USER"] = df_crm["email_norm"].map(map_users)

    # 5. CLIENTS
    df_clients = pd.DataFrame({
        "ID_CLIENT": df_crm["id_client"],
        "CIVILITE": df_crm["civilite"].replace("", None),
        "NOM_CLIENT": df_crm["nom"].str.strip(),
        "PRENOM_CLIENT": df_crm["prenom"].str.strip(),
        "DATE_NAISSANCE": df_crm["date_naissance"].replace("", None),
        "TELEPHONE": df_crm["telephone"].replace("", None),
        "DATE_CREATION": df_crm["date_creation"].replace("", None),
        "DATE_DERNIER_ACHAT": df_crm["date_dernier_achat"].replace("", None),
        "DATE_DERNIER_CONTACT": df_crm["date_dernier_contact"].replace("", None),
        "NB_ACHATS": pd.to_numeric(df_crm["nb_achats"], errors="coerce").fillna(0).astype(int),
        "MONTANT_TOTAL_EUR": pd.to_numeric(df_crm["montant_total_eur"], errors="coerce").fillna(0.0).round(2),
        "CONSENTEMENT_NEWSLETTER": pd.array(
            [_parser_consentement(v) for v in df_crm["consentement_newsletter"]],
            dtype="boolean",
        ),
        "CANAL_ACQUISITION": df_crm["canal_acquisition"].replace("", None),
        "ID_ADRESSE": df_crm["ID_ADRESSE"].astype(int),
        "ID_USER": df_crm["ID_USER"].astype(int),
        "COMMENTAIRE_CONSEILLER": df_crm["commentaire_conseiller"].replace("", None),
    })

    ok, _, nrows, _ = write_pandas(
        conn,
        df_clients,
        table_name="CLIENTS",
        auto_create_table=False,
        overwrite=True,
    )
    if not ok:
        raise RuntimeError("Échec du chargement de CLIENTS")
    print(f"Table CLIENTS chargée : {nrows} lignes.")

    # 6. CONNEXIONS (journal des connexions historique)
    jrn_path = RACINE / "data/02_silver/journal_connexions.csv"
    df_jrn = pd.read_csv(jrn_path, sep=";", dtype=str, keep_default_na=False)
    df_connexions = df_jrn.replace("", None)
    df_connexions.columns = [c.upper() for c in df_connexions.columns]

    ok, _, nrows, _ = write_pandas(
        conn,
        df_connexions,
        table_name="CONNEXIONS",
        auto_create_table=False,
        overwrite=True,
    )
    if not ok:
        raise RuntimeError("Échec du chargement de CONNEXIONS")
    print(f"Table CONNEXIONS chargée : {nrows} lignes.")


def main():
    creds = charger_credentials_snowflake()
    conn = snowflake.connector.connect(**creds)
    try:
        charger_tables_gold_f1(conn)
        charger_crm_et_connexions(conn)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    main()
