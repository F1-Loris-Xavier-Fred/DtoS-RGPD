# Plan de passage de la V1 à la V2 (Adapté à la structure actuelle du projet)

Objectif : intégrer les exigences et le dossier RGPD directement dans notre structure de projet V2 mise en place (`scripts/`, `modeles_rendu/`, `data/02_silver/`, `onglets/`, etc.).

## Checklist d'avancement

### Structure et données

- [x] Extraire le CRM dans `data/02_silver/crm_clients.csv`.
- [x] Extraire le journal des connexions dans `data/02_silver/journal_connexions.csv`.
- [x] Identifier les 18 colonnes du CRM et les 6 colonnes du journal.
- [x] Créer les documents S51 dans `modeles_rendu/`.
- [x] Ajouter les nouvelles entités CRM/RGPD au MCD.
- [x] Corriger le MPD DBML dans `docs/code_dbdiagram.md`.
- [x] Ajouter les tables CRM/RGPD au script SQL `sql/snowflake_init.sql`.
- [ ] Exécuter le script SQL mis à jour dans Snowflake.
- [ ] Charger les données CRM dans les tables Snowflake correspondantes.
- [ ] Verifier les contraintes et les clés étrangères sur une base vide.
- [ ] Ajouter le secret `SEL_PSEUDO` dans `.env` ou `st.secrets`, sans le commiter.

### Documentation Merise

- [x] Mettre a jour le lien vers le MCD PNG dans `modeles_rendu/01_documentation_base.md`.
- [x] Creer le MPD PNG ou confirmer que le fichier DBML sert de rendu final.
- [ ] Completer les contraintes, les chemins de scripts et les nombres de lignes charges.
- [ ] Décrire les transformations CRM faites entre les CSV et les tables SQL.
- [ ] Verifier la cardinalité entre utilisateur et client : un utilisateur peut exister sans client.

### Exploration CRM

- [x] Constater les valeurs manquantes principales du CRM.
- [x] Repérer les problèmes de typage et de cohérence des dates.
- [x] Lire des commentaires et repérer coordonnées, données bancaires, données sensibles et jugements.
- [ ] Vérifier les exemples de doublons avec une clé fiable.
- [ ] Comptabiliser les valeurs manquantes dans toutes les colonnes du CRM.
- [ ] Relever au moins 50 commentaires lus manuellement dans la preuve d'exploration.
- [ ] Documenter les résultats dans `modeles_rendu/01_documentation_base.md`.

### Journal des connexions

- [x] Garder les tentatives indépendantes des utilisateurs : aucune FK vers `USERS`.
- [ ] Adapter `sql/snowflake_init.sql` avec l'identifiant `varchar(10)` du journal.
- [ ] Ajouter un identifiant de connexion cohérent dans la table applicative.
- [ ] Vérifier que P5 supprime les événements après un an.
- [ ] Vérifier que P5 masque les e-mails et téléphones saisis.
- [ ] Documenter l'accès limité et la durée de conservation d'un an.

### Procédures P1 à P6

- [ ] P1 — `p1_doublons` : identifier les doublons sans utiliser seulement le nom.
- [ ] P2 — `p2_minimisation` : calculer les tranches d'âge et remplacer les consentements invalides.
- [ ] P2 — supprimer `date_naissance` après transformation.
- [ ] P3 — `p3_commentaires` : construire les motifs e-mail, téléphone et IBAN.
- [ ] P3 — construire une liste de mots sensibles et excessifs à partir des commentaires lus.
- [ ] P3 — tester les masquages et suppressions sur des échantillons.
- [ ] P4 — utiliser `date_dernier_contact`, pas `date_dernier_achat`.
- [ ] P4 — supprimer les fiches inactives depuis plus de trois ans.
- [ ] P4 — vérifier que `statistiques_anonymes` ne contient aucun identifiant individuel.
- [ ] P5 — supprimer les événements de plus d'un an.
- [ ] P5 — masquer les données identifiantes saisies dans le journal.
- [ ] P6 — générer un HMAC-SHA256 avec `SEL_PSEUDO`.
- [ ] P6 — conserver uniquement les colonnes de `clients_analyse`.
- [ ] P6 — vérifier qu'il n'y a aucune FK vers `clients`.
- [ ] Tester chaque procédure sur une base neuve.
- [ ] Relancer le script une deuxième fois : P1 à P5 doivent modifier 0 ligne.

### Registre des traitements

- [ ] Terminer l'inventaire colonne par colonne dans `modeles_rendu/02_registre_traitements.md`.
- [ ] Renseigner les traitements T1 à T4 avec leurs finalités.
- [ ] Rédiger une fiche complète par traitement : base légale, données, destinataires, hébergement, durée, sécurité.
- [ ] Faire rédiger au moins une fiche par membre.
- [ ] Faire relire les fiches par un membre qui ne les a pas écrites.
- [ ] Signaler que `clients_analyse` reste pseudonymisée, pas anonymisée.

### Preuves et validation

- [ ] Compléter `modeles_rendu/03_procedures_tri.md`.
- [ ] Produire la sortie du premier passage.
- [ ] Produire la sortie du second passage.
- [ ] Exécuter l'échantillon avant/après pour P1 à P6.
- [ ] Mesurer les faux positifs et les oublis.
- [ ] Conserver la preuve dans `journal_tri`.
- [ ] Justifier la fréquence de chaque procédure.
- [ ] Compléter `modeles_rendu/04_note_veille.md`.
- [ ] Compléter `modeles_rendu/05_audit_croise.md`.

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
