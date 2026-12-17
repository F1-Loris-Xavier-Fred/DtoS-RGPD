# 01 · Documentation de la base

**Groupe : FLX - Data to Survive**
**Membres : Frédéric ARNOULD - Loris BRIQUET - Xavier DAMIENS**
**À remplir : lundi 14 (étapes 2 à 6)**

> Remplissez dans l'ordre. Remplacez chaque `…` par votre réponse. Ne supprimez pas les titres.

---

<a id="constats"></a>
## 1. Constats d'exploration (étape 2)

### Nombre de lignes et de colonnes de `crm_clients.csv` : 
- 1245 lignes
- 18 colonnes

### Nombre de lignes et de colonnes de `journal_connexions.csv` :
- 3272 lignes
- 6 colonnes

### Colonnes avec des valeurs manquantes, et combien :
- `date_dernier_achat`: 173
- `consentement_newsletter`: 136
- `commentaire_conseiller`: 792

### Problèmes repérés dans le CRM (un par ligne, avec un exemple d'`id_client`) :
- **Problèmes de typage :**
  - `code_postal` : int64 → texte (ex. CLI00021, le code postal commence par 0).
  - `date_naissance`, `date_creation`, `date_dernier_achat`, `date_dernier_contact` : str → date.
  - `consentement_newsletter` : str → booléen ; les valeurs vides deviennent False selon le brief.
- **Problèmes de doublons potentiels :** 
  - même `email` et mêmes `nom`/`prenom`, à vérifier avant de conclure qu'il s'agit de la même personne (ex. CLI00017 et CLI01228).
- **Problèmes de cohérence des dates :**
  - `date_dernier_achat` antérieure à `date_creation` (ex. CLI00232).
- **Problèmes de cohérence des achats :**
  - `nb_achats` égal à 0 alors que `montant_total_eur` est positif (ex. CLI00274).

### Problèmes repérés dans les commentaires (au moins 50 lus manuellement) :
- La vérification manuelle a confirmé la présence de coordonnées personnelles (ex. CLI00038), de données bancaires (ex. CLI00021), ainsi que de mentions sensibles ou de jugements sur les clients (ex. CLI00081, CLI00069). Ces contenus contreviennent aux consignes du brief RGPD et doivent être masqués ou supprimés selon la procédure P3.


### Problèmes repérés dans le journal des connexions :
- **Problème de typage :**
  - `horodatage`, str → date/heure.
- **Problèmes RGPD vérifiés manuellement dans le CSV :**
  - Chaque entrée contient `identifiant_saisi` et `adresse_ip` en clair. Ce sont des données personnelles non anonymisées ; leur accès doit être limité et leur conservation limitée à un an, conformément au brief.

---

<a id="modele"></a>
## 2. Modèle (étape 3)

### Liens vers les modèles
- Lien vers le MCD mis à jour : [MCD](../docs/MCD-DtoS-RGPD.png)
- Lien vers le MPD DBML : [code_dbdiagram](../docs/code_dbdiagram.md)

### Entité CLIENT
- Identifiant : `ID_CLIENT` dans `CLIENTS`.
- Le code postal est porté par `VILLES`, liée à `RUES`, puis à `ADRESSES`.
- `CIVILITE`, `CANAL_ACQUISITION` et `COMMENTAIRE_CONSEILLER` sont directement stockés dans `CLIENTS`.
- `DATE_NAISSANCE` est une donnée source temporaire : P2 la remplace par `TRANCHE_AGE` puis la supprime.
- Chaque client possède exactement un compte via `CLIENTS.ID_USER`.
- `CLIENTS` a une adresse obligatoire via `CLIENTS.ID_ADRESSE`.
- `CLIENTS_ANALYSE` n'a aucune FK vers `CLIENTS`.

### Entité UTILISATEUR
- Identifiant : `ID_USER` dans `USERS`.
- D'où viennent les utilisateurs : des comptes de connexion de l'application.
- Chaque client possède un compte utilisateur ; les administrateurs peuvent exister sans client.
- `NOM_USER` est l'identifiant unique actuel de Snowflake ; il doit contenir l'e-mail de connexion.

### Entité CONNEXION
- Identifiant : `ID_EVENEMENT` dans `CONNEXIONS` ou `LOGIN_LOGS`, selon la table finale Snowflake.

### Association UTILISATEUR — CONNEXION
- Cardinalité : aucune association directe dans le modèle ; `CONNEXIONS` ou `LOGIN_LOGS` ne contient pas de clé étrangère vers `USERS`.
- Justification : les tentatives sont journalisées indépendamment des comptes, qu’ils soient connus ou non.
- Que fait-on d'une tentative avec un identifiant inconnu : on conserve l’événement et l’identifiant saisi, sans créer de compte ni de lien vers `USERS`.
- Protection : `identifiant_saisi` peut permettre d’identifier une personne ; le journal reste donc une donnée personnelle, à accès limité et conservée un an selon le brief.

---

<a id="scripts"></a>
## 3. Scripts (étape 4)

### Chemins et commande
- Chemin du script SQL de création : `sql/snowflake_init.sql`
- Chemin du script de chargement F1 : `scripts/load_snowflake.py`
- Chemin des procédures RGPD : `scripts/tri_rgpd.py`
- Commande RGPD locale : `python scripts/tri_rgpd.py --base donnees/projet.db --date 2026-12-14`

### Contraintes posées
Clé primaire, clé étrangère, NOT NULL et unicité :
- Chaque fiche CRM est identifiée par `id_client`.
- `id_utilisateur` est unique dans `clients` : un client possède un seul compte, tandis qu'un administrateur peut ne pas avoir de client.
- `id_adresse` est obligatoire dans le modèle cible.
- `mail_user` est obligatoire et unique dans `utilisateurs`.
- `id_client` de `clients_analyse` porte un HMAC complet sans clé étrangère vers `clients`.
- `resultats_laps` utilise la clé composite `(id_grand_prix, id_pilote, id_lap)`.

### Rejouabilité
- Le script est rejouable : P1 à P5 ont été exécutés une première fois puis une seconde fois sur la même base locale.
- La seconde exécution a produit `0 ligne modifiée` pour P1 à P5.
- P6 recrée `clients_analyse` à chaque passage après le calcul HMAC.

### Nombre de lignes chargées
- clients : 1245 fiches sources ; 1200 après P1 ; 843 après P4, P1-P4.
- utilisateurs : 1245 comptes dérivés de l'e-mail source avant P4.
- connexions : 3272 tentatives sources ; 1322 après P5.

### Journalisation depuis l'application (étape 5)
- Fichier et fonction modifiés : `onglets/auth.py`, fonction `enregistrer_tentative_login`.
- Ce qui est enregistré à chaque tentative : horodatage, identifiant saisi, résultat, motif et navigateur.
- Ce qui n'est jamais enregistré : mot de passe et hash de mot de passe.
- Limite connue : la persistance dépend de l'hébergement et Snowflake ; un fichier SQLite local peut être perdu au redéploiement.

---

<a id="dictionnaire"></a>
## 4. Dictionnaire des données (étape 6)

> Une fiche par colonne. Copiez le bloc autant de fois que nécessaire.

### Table : clients

#### Colonnes principales
- `id_client` : `VARCHAR(10)`, brute, identifiant indirectement identifiant.
- `civilite` : `VARCHAR(30)`, brute ou NULL, indirectement identifiante.
- `nom_client` / `prenom_client` : `VARCHAR(250)`, directement identifiants.
- `date_naissance` : `DATE`, brute, temporaire, supprimée par P2.
- `telephone` : `VARCHAR(20)`, indirectement identifiant.
- `date_creation`, `date_dernier_achat`, `date_dernier_contact` : `DATE`, brutes.
- `nb_achats` : `INT`, valeur CRM.
- `montant_total_eur` : `DECIMAL(12,2)`, valeur CRM.
- `consentement_newsletter` : `BOOLEAN`, nettoyée par P2.
- `canal_acquisition` : `VARCHAR(50)`, valeur CRM.
- `commentaire_conseiller` : `TEXT`, nettoyé par P3.

### Table : utilisateurs

#### Colonnes principales
- `id_utilisateur` : `INT`, clé primaire.
- `mail_user` : `VARCHAR(255)`, directement identifiant et identifiant de connexion.
- `mdp_user_hash` : `VARCHAR(255)`, hash bcrypt.
- `role_user` : `VARCHAR(255)`, rôle applicatif.

### Table : journal_connexions

#### Colonnes principales
- `id_evenement` : identifiant de la tentative.
- `horodatage` : date et heure.
- `identifiant_saisi` : directement identifiant.
- `adresse_ip` : indirectement identifiante.
- `resultat` : succès ou échec.
- `navigateur` : chaîne technique d'environnement.

---

<a id="transformations"></a>
## 5. Transformations au chargement (étape 6)

> Une fiche par transformation. Les transformations des procédures de tri (mercredi) vont dans le fichier 03.

### Transformation 1
- Ce qui est fait : conversion des dates en types date/heure et du consentement en booléen.
- Pourquoi : permettre les calculs de durée, d'âge et de consentement.
- Colonnes concernées : `date_naissance`, `date_creation`, `date_dernier_achat`, `date_dernier_contact`, `consentement_newsletter`, `horodatage`.
- Nombre de lignes modifiées : à mesurer lors du chargement final.
- Où dans le code : `scripts/tri_rgpd.py`, fonctions P2 et P5.

### Transformation 2
- Ce qui est fait : conversion des identifiants e-mail en HMAC-SHA256 pour `clients_analyse`.
- Pourquoi : éviter un identifiant direct tout en conservant une clé de rapprochement contrôlée.
- Colonnes concernées : `utilisateurs.mail_user` → `clients_analyse.id_client`.
- Nombre de lignes modifiées : 843 dans le test local.
- Où dans le code : `scripts/tri_rgpd.py`, fonction `p6_pseudonymisation`.
