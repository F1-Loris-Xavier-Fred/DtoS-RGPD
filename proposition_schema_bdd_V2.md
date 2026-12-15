# Tables CRM/RGPD — V2

Convention : `(PK)` clé primaire, `(FK)` clé étrangère, `nullable` valeur facultative.

## Zone privée — accès limité

### Référentiels

civilites
    id_civilite (PK)
    libelle (unique)
    actif

canaux_acquisition
    id_canal (PK)
    libelle (unique)
    actif

### Adresses actuelles

villes
    id_ville (PK)
    nom_ville

rues
    id_rue (PK)
    nom_rue
    id_ville (FK)

adresses
    id_adresse (PK)
    numero
    code_postal (texte)
    id_rue (FK)

### Données clients

clients
    id_client (PK)
    nom
    prenom
    tranche_age
    date_creation
    date_dernier_achat (nullable)
    date_dernier_contact (nullable)
    nb_achats
    montant_total_eur
    consentement_newsletter (booleen, vide = False)
    id_adresse (FK, nullable)
    id_civilite (FK, nullable)
    id_canal (FK)

coordonnees_clients
    id_coordonnee (PK)
    type_coord (valeur controlee : EMAIL ou TELEPHONE)
    valeur
    principale
    id_client (FK)

commentaires_clients
    id_commentaire (PK)
    contenu_nettoye
    date_commentaire (nullable pour les commentaires importes sans date)
    id_client (FK)
    id_user (FK, nullable pour les commentaires importes sans auteur)

### Ventes detaillees — a creer lorsque les donnees existent

ventes
    id_vente (PK)
    date_vente
    statut
    montant_ht
    montant_tva
    montant_ttc
    id_client (FK, nullable si vente non rattachee a un client identifie)

lignes_vente
    id_ligne_vente (PK)
    quantite
    prix_unitaire_ht
    taux_tva
    remise (nullable)
    id_vente (FK)
    id_produit (FK, nullable si aucun catalogue produit n'existe)

produits (uniquement si un catalogue produit est gere)
    id_produit (PK)
    reference_interne (unique)
    designation
    actif

### Comptes et journalisation

users
    id_user (PK)
    nom_user (unique)
    mdp_user_hash
    role_user
    id_client (FK, nullable, unique)

tentatives_connexion
    id_evenement (PK)
    horodatage
    identifiant_saisi
    adresse_ip
    resultat
    navigateur
    id_user (FK, nullable si identifiant inconnu)

## Zone d'analyse — pseudonymisee, acces applicatif limite

clients_analyse
    id_client_pseudo (PK, HMAC)
    tranche_age
    nb_achats
    montant_total_eur
    id_canal (FK vers le referentiel, si necessaire a l'analyse)

Cette table est reconstruite par P6 et ne contient pas de nom, d'adresse,
d'e-mail, de telephone ni de commentaire. Elle reste une table de donnees
personnelles pseudonymisees, pas une table publique. Ne pas ajouter de FK
directe vers clients.

## Zone publique — optionnelle, uniquement pour des statistiques anonymes

statistiques_anonymes
    id_statistique (PK)
    periode (nullable)
    tranche_age (nullable)
    id_canal (FK, nullable)
    nb_clients
    nb_achats
    montant_total_eur

Ne conserver ici que des agregats sans identifiant individuel et supprimer
ou regrouper les petits effectifs qui pourraient permettre une reidentification.

## Regles de conception retenues

- Un client a une adresse actuelle ; les adresses peuvent etre partagees.
- Un client peut avoir plusieurs coordonnees ; au plus une principale par type.
- Les consentements stockent uniquement l'etat courant ; une valeur vide du CSV
  est convertie en False.
- Les achats restent des agregats tant que les transactions detaillees ne sont
  pas disponibles ; ne pas creer de fausses lignes d'achats.
- Les ventes et leurs lignes ne sont ajoutees que lorsqu'une source fournit les
  transactions detaillees.
- Aucune `reference_externe` n'est ajoutee sans systeme source externe identifie.
  Si une integration apparait, ajouter la reference avec l'identifiant du systeme
  source et definir une unicite combinee entre les deux.
- Si les ventes detaillees sont chargees, calculer les indicateurs d'achat du
  client depuis les ventes plutot que de maintenir des totaux contradictoires.
- Si les ventes detaillees sont chargees, calculer les indicateurs d'achat du
  client depuis les ventes plutot que de maintenir des totaux contradictoires.
- Les commentaires sont historises et nettoyes selon P3. Ne pas inventer de
  date ou d'auteur pour les commentaires importes.
- Un client et un compte utilisateur sont lies en 1-1 optionnel via
  `users.id_client`. Les comptes du personnel peuvent ne pas etre lies a un client.
- Le journal de connexions reste prive et est conserve un an selon le brief.
- En V2, migrer `LOGIN_LOGS` vers `tentatives_connexion` ou le remplacer pour eviter
  deux journaux enregistrant les memes tentatives.
- La date de naissance n'est pas conservee : utiliser une tranche d'age.
