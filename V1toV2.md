# Plan de passage de la V1 à la V2 (Adapté à la structure actuelle du projet)

Objectif : intégrer les exigences et le dossier RGPD directement dans notre structure de projet V2 mise en place (`scripts/`, `modeles_rendu/`, `data/02_silver/`, `onglets/`, etc.).

## 1. Structure réelle du projet V2
- **Dossiers principaux en place :**
  - `data/02_silver/` (contient notamment `crm_clients.csv` et `journal_connexions.csv`)
  - `scripts/` (contient `tri_rgpd.py`, `load_snowflake.py`, etc.)
  - `modeles_rendu/` (contient les 5 fichiers de documentation et registre RGPD : `01_documentation_base.md` à `05_audit_croise.md`)
  - `onglets/` (contient les modules Streamlit `auth.py`, `admin.py`, etc.)
  - `sql/` (contient `snowflake_init.sql`)
- **Brief de référence :** `brief_rgpd.md` à la racine.

## 2. Organisation des données et exploration
- **Où :** Les sources fournies (`crm_clients.csv`, `journal_connexions.csv`) sont positionnées dans `data/02_silver/` (et issues du zip initial extrait).
- **Documentation :** Compléter directement les fichiers situés dans `modeles_rendu/` (`01_documentation_base.md`, `02_registre_traitements.md`, etc.).

## 3. Base de données et Snowflake V2
- **Structure :** `sql/snowflake_init.sql` crée les tables F1, utilisateurs, connexions, adresse, CRM, analyse pseudonymisée et statistiques anonymes.
- **Nouvelles tables CRM/RGPD :** `VILLES`, `RUES`, `ADRESSES`, `CLIENTS`, `CLIENTS_ANALYSE`, `STATISTIQUES_ANONYMES`.
- **MPD :** `docs/code_dbdiagram.md` contient les définitions DBML corrigées.
- **Rappel de conception (Merise) :**
  
> **Merise :**
  > - **MCD** → Schéma des **entités** et associations avec les **cardinalités** *(pas encore des tables)*.
  > - **MRD / MLD** → Schéma des **tables** reliées par des flèches avec les **clés primaires (PK) et étrangères (FK)** *(le MLD est le schéma visuel, le MRD est la version texte)*.
  > - **MPD** → Le même schéma avec les **types de données** (`INT`, `VARCHAR`...), qui sert à générer le **fichier SQL** de création de la BDD.
  > 
- **Sécurité & Logs :** La journalisation est gérée dans `onglets/auth.py` avec `LOGIN_LOGS`. Il n'y a aucune FK vers `USERS`; les identifiants sont conservés indépendamment de l'existence du compte.

## 4. Implémentation des procédures RGPD (P1 à P6)
- **Script :** `scripts/tri_rgpd.py` est conservé dans sa version initiale, avec les fonctions P1 à P6 à compléter par l'équipe.
- **Exécution :** Lancer le script en passant la date de référence et le secret HMAC (via variable d'environnement, jamais stocké dans le code). Le script doit être rejouable (idempotent).

## 5. Application Streamlit et Sécurité
- **Authentification & Rôles :** Gérés dans `onglets/auth.py` et `onglets/admin.py` (rôles `admin` et `lecteur`).
- **Secrets :** Configuration via `.streamlit/secrets.toml` ou les secrets de Streamlit Community Cloud (jamais commités).

## 6. Validation et Livrables
- Remplir et valider l'ensemble des 5 modèles de rendu dans `modeles_rendu/`.
- S'assurer que le code respecte la minimisation des données, la pseudonymisation et les durées de conservation fixées par le brief RGPD (`brief_rgpd.md`).
