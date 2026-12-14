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
- **Structure :** Le script d'initialisation `sql/snowflake_init.sql` crée les tables nécessaires (dont `USERS` et la table de logs/connexions).
- **Rappel de conception (Merise) :**
  
> **Merise :**
  > - **MCD** → Schéma des **entités** et associations avec les **cardinalités** *(pas encore des tables)*.
  > - **MRD / MLD** → Schéma des **tables** reliées par des flèches avec les **clés primaires (PK) et étrangères (FK)** *(le MLD est le schéma visuel, le MRD est la version texte)*.
  > - **MPD** → Le même schéma avec les **types de données** (`INT`, `VARCHAR`...), qui sert à générer le **fichier SQL** de création de la BDD.
  > 
- **Sécurité & Logs :** La journalisation des connexions est gérée dans `onglets/auth.py` et s'appuie sur Snowflake (table `LOGIN_LOGS` / `CONNEXION`). Aucun mot de passe en clair ni information excessive dans les logs.

## 4. Implémentation des procédures RGPD (P1 à P6)
- **Script :** Le script `scripts/tri_rgpd.py` contient la structure des procédures P1 à P6 à compléter (doublons, minimisation, durées de conservation, pseudonymisation, etc.).
- **Exécution :** Lancer le script en passant la date de référence et le secret HMAC (via variable d'environnement, jamais stocké dans le code). Le script doit être rejouable (idempotent).

## 5. Application Streamlit et Sécurité
- **Authentification & Rôles :** Gérés dans `onglets/auth.py` et `onglets/admin.py` (rôles `admin` et `lecteur`).
- **Secrets :** Configuration via `.streamlit/secrets.toml` ou les secrets de Streamlit Community Cloud (jamais commités).

## 6. Validation et Livrables
- Remplir et valider l'ensemble des 5 modèles de rendu dans `modeles_rendu/`.
- S'assurer que le code respecte la minimisation des données, la pseudonymisation et les durées de conservation fixées par le brief RGPD (`brief_rgpd.md`).
