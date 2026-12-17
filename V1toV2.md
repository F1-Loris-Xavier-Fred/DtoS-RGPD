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
- [ ] Charger les tables F1 (PAYS, CIRCUITS, etc.) avec `scripts/load_snowflake.py`.
- [ ] Créer les comptes administrateurs dans `DTOS.GOLD.USERS` via Snowflake.
- [ ] Importer les CSV RGPD (`clients_analyse.csv`, `statistiques_anonymes.csv`, etc.) dans Snowflake.
- [ ] Vérifier les contraintes de clés étrangères dans Snowflake après import.
- [ ] Sécuriser les accès aux tables P6 et statistiques : restreindre les accès aux rôles autorisés uniquement.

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

- [x] P1 — programmer `p1_doublons` : identifier les doublons par e-mail puis nom/prénom/date de naissance.
- [x] P2 — programmer `p2_minimisation` : calculer les tranches d'âge et remplacer les consentements invalides.
- [x] P2 — supprimer `date_naissance` après transformation.
- [x] P3 — programmer `p3_commentaires` : motifs e-mail, téléphone et IBAN.
- [ ] P3 — construire une liste validée de mots sensibles et excessifs.
- [ ] P3 — valider les masquages et suppressions sur des échantillons réels.
- [x] P4 — programmer `date_dernier_contact`, pas `date_dernier_achat`.
- [x] P4 — supprimer les fiches inactives depuis plus de trois ans.
- [x] P4 — produire `statistiques_anonymes` sans identifiant individuel.
- [x] P5 — supprimer les événements de plus d'un an.
- [x] P5 — masquer les e-mails et téléphones saisis dans le journal.
- [x] P6 — générer un HMAC-SHA256 avec `SEL_PSEUDO`.
- [x] P6 — conserver uniquement les colonnes de `clients_analyse`.
- [x] P6 — aucune FK vers `clients`.
- [x] Tester chaque procédure sur une base locale neuve.
- [x] Relancer le script une deuxième fois : P1 à P5 ont modifié 0 ligne.
- [ ] Valider les résultats sur une base fournie à l'équipe.
- [ ] Mesurer les faux positifs et les faux négatifs P1-P5 sur des échantillons.
- [ ] Finaliser la liste des mots P3 après lecture manuelle d'au moins 50 commentaires.

### Registre des traitements

- [x] Terminer l'inventaire des colonnes principales dans `modeles_rendu/02_registre_traitements.md`.
- [x] Renseigner les traitements T1 à T4 avec leurs finalités.
- [x] Préparer les quatre fiches du registre avec données, durée, sécurité et hébergement à confirmer.
- [ ] Faire rédiger au moins une fiche par membre.
- [ ] Faire relire les fiches par un membre qui ne les a pas écrites.
- [x] Signaler que `clients_analyse` reste pseudonymisée, pas anonymisée.

### Preuves et validation

- [x] Compléter les résultats vérifiables dans `modeles_rendu/03_procedures_tri.md`.
- [x] Produire la sortie du premier passage.
- [x] Produire la sortie du second passage.
- [ ] Exécuter l'échantillon avant/après pour P1 à P6.
- [ ] Mesurer les faux positifs et les oublis.
- [ ] Vérifier que les exports privés ne contiennent pas de données identifiantes inutiles avant leur transfert.
- [x] Conserver la preuve dans `modeles_rendu/03_procedures_tri.md`.
- [ ] Justifier la fréquence de chaque procédure.
- [x] Compléter les éléments vérifiables dans `modeles_rendu/04_note_veille.md`.
- [x] Compléter l'audit local dans `modeles_rendu/05_audit_croise.md`.
- [ ] Finaliser l'audit croisé avec le dépôt du groupe reçu.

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
