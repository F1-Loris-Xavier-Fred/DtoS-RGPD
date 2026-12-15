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
- Lien vers le MPD mis à jour : [MPD](../docs/MPD-DtoS-RGPD.png) (à créer)

### Entité CLIENT
- Identifiant : `ID_CLIENT` dans `CLIENTS`.
- Lien avec les tables de votre projet (oui/non, lequel, pourquoi) : Oui. `CLIENTS` est lié facultativement à `CIVILITES` et `ADRESSES`, obligatoirement à `CANAUX_ACQUISITION`, et à plusieurs `COORDONNEES_CLIENTS` et `COMMENTAIRES_CLIENTS`. Chaque client est associé à exactement un compte dans `USERS` via `CLIENTS.ID_USER`. Une vente pourra lui être associée lorsque les ventes détaillées seront disponibles. Il n’a pas de lien direct avec `CLIENTS_ANALYSE`, afin de préserver la séparation RGPD.

### Entité UTILISATEUR
- Identifiant : `ID_USER` dans `USERS`.
- D'où viennent les utilisateurs : des comptes de connexion de l’application. Chaque client possède un compte utilisateur ; les administrateurs et autres comptes internes peuvent exister sans être liés à un client. La connexion utilise `MAIL_CONNEXION`, unique, et un mot de passe stocké sous forme de hash.

### Entité CONNEXION
- Identifiant : `ID_EVENEMENT` dans `TENTATIVES_CONNEXION`.

### Association UTILISATEUR — CONNEXION
- Cardinalité côté UTILISATEUR, avec la phrase qui la justifie : Un utilisateur peut avoir zéro à plusieurs tentatives de connexion (0,N), car il peut ne s’être jamais connecté ou avoir tenté de se connecter plusieurs fois.
- Cardinalité côté CONNEXION, avec la phrase qui la justifie : Une tentative est associée à zéro ou un utilisateur (0,1) : si l’identifiant est reconnu, elle est liée au compte correspondant ; sinon, aucun utilisateur n’est associé.
- Que fait-on d'une tentative avec un identifiant inconnu : On conserve l’événement avec `ID_USER` à `NULL`, sans créer de faux compte utilisateur.

---

<a id="scripts"></a>
## 3. Scripts (étape 4)

### Chemins et commande
- Chemin du script SQL de création : …
- Chemin du script de chargement : …
- Commande pour tout recréer depuis zéro : …

### Contraintes posées
Clé primaire, clé étrangère, NOT NULL, CHECK… et pourquoi :
- …
- …

### Rejouabilité
- Le script est-il rejouable ? Comment l'avez-vous vérifié : …

### Nombre de lignes chargées
- clients : …
- utilisateurs : …
- connexions : …

### Journalisation depuis l'application (étape 5)
- Fichier et fonction modifiés : …
- Ce qui est enregistré à chaque tentative : …
- Ce qui n'est jamais enregistré, et pourquoi : …
- Limite connue (hébergement, redéploiement) : …

---

<a id="dictionnaire"></a>
## 4. Dictionnaire des données (étape 6)

> Une fiche par colonne. Copiez le bloc autant de fois que nécessaire.

### Table : clients

#### Colonne : …
- Type : …
- Signification : …
- Brute ou calculée : …
- Valeurs possibles ou format : …
- Donnée personnelle (oui/non) : …

### Table : utilisateurs

#### Colonne : …
- Type : …
- Signification : …
- Brute ou calculée : …
- Valeurs possibles ou format : …
- Donnée personnelle (oui/non) : …

### Table : journal_connexions

#### Colonne : …
- Type : …
- Signification : …
- Brute ou calculée : …
- Valeurs possibles ou format : …
- Donnée personnelle (oui/non) : …

---

<a id="transformations"></a>
## 5. Transformations au chargement (étape 6)

> Une fiche par transformation. Les transformations des procédures de tri (mercredi) vont dans le fichier 03.

### Transformation 1
- Ce qui est fait : …
- Pourquoi : …
- Colonnes concernées : …
- Nombre de lignes modifiées : …
- Où dans le code (fichier, fonction) : …

### Transformation 2
- Ce qui est fait : …
- Pourquoi : …
- Colonnes concernées : …
- Nombre de lignes modifiées : …
- Où dans le code (fichier, fonction) : …
