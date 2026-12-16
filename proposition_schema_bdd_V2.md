# Proposition de schema de base de donnees — V2

Cette proposition couvre le CRM et les exigences RGPD. Elle reste a aligner
avec le MPD final du projet. `(PK)` indique la cle primaire, `(FK)` la cle
etrangere et `nullable` une valeur facultative. Les cles primaires sont placees
en premier et les cles etrangeres a la fin de chaque table.

## Zone privee — CRM et comptes

Acces limite aux personnes et services qui en ont besoin.

### Referentiels

#### `civilites`

- `id_civilite` (PK)
- `libelle` (unique) : par exemple `Monsieur`, `Madame`, `Autre`,
  `Ne souhaite pas repondre`
- `actif`

Une civilite non renseignee est representee par l'absence de reference dans
`clients`, et non par une civilite inventee.

#### `canaux_acquisition`

- `id_canal` (PK)
- `libelle`
- `actif`

### Adresses postales

#### `villes`

- `id_ville` (PK)
- `nom_ville`

#### `rues`

- `id_rue` (PK)
- `nom_rue`
- `id_ville` (FK)

#### `adresses`

- `id_adresse` (PK)
- `numero` (nullable)
- `code_postal` (texte)
- `id_rue` (FK)

#### Regles d'adresse

- Un client peut ne pas avoir d'adresse, ou avoir une adresse actuelle.
- Une adresse postale peut etre associee a plusieurs clients.
- Le code postal appartient a l'adresse, pas a la ville.

### Clients et coordonnees

#### `clients`

- `id_client` (PK)
- `nom`
- `prenom`
- `tranche_age` (nullable si elle ne peut pas etre calculee)
- `date_creation`
- `date_dernier_achat` (nullable)
- `date_dernier_contact` (nullable)
- `nb_achats`
- `montant_total_eur`
- `consentement_newsletter` (booleen ; une valeur vide a l'import devient `False`)
- `id_adresse` (FK, nullable)
- `id_civilite` (FK, nullable)
- `id_canal` (FK, nullable)
- `id_user` (FK, obligatoire et unique)

Chaque client est associe a exactement un compte utilisateur. Les utilisateurs
qui ne sont pas clients, comme les administrateurs, n'ont pas de client associe.

#### `coordonnees_clients`

- `id_coordonnee` (PK)
- `type_coord` (valeur controlee : `EMAIL` ou `TELEPHONE`)
- `valeur`
- `principale`
- `id_client` (FK)

Un client peut avoir plusieurs coordonnees. Au plus une coordonnee par type et
par client est principale. Le nom, l'e-mail et le telephone ne sont pas dupliques
comme colonnes dans `clients`.

#### `commentaires_clients`

- `id_commentaire` (PK)
- `contenu_nettoye`
- `date_commentaire` (nullable pour les commentaires historiques sans date)
- `id_client` (FK)
- `id_user` (FK, nullable pour les commentaires historiques sans auteur)

Les nouveaux commentaires sont historises. Le contenu est traite selon P3 ;
aucune date ni aucun auteur ne sont inventes pour les imports anciens.

### Comptes utilisateurs

#### `users`

- `id_user` (PK)
- `mail_connexion` (unique)
- `mdp_user_hash`
- `role_user`

`mail_connexion` est l'adresse utilisee pour se connecter. Le mot de passe n'est
jamais stocke en clair. Un utilisateur peut etre un client ou un compte interne
sans client associe.

### Tentatives de connexion

#### `tentatives_connexion`

- `id_evenement` (PK)
- `horodatage`
- `identifiant_saisi`
- `adresse_ip`
- `resultat`
- `navigateur`

Cette table n'a **aucune cle etrangere vers `users`**. Les tentatives sont
journalisees independamment de l'existence d'un compte. L'horodatage n'est pas
unique : plusieurs tentatives peuvent avoir lieu au meme instant. Le champ
`identifiant_saisi` peut identifier une personne ; le journal est prive et
conserve un an selon le brief.

## Ventes detaillees — a ajouter si les transactions deviennent disponibles

Les totaux actuellement presents dans le CRM ne permettent pas de creer de
fausses ventes ou lignes de vente.

#### `ventes`

- `id_vente` (PK)
- `date_vente`
- `statut`
- `montant_ht`
- `montant_tva`
- `montant_ttc`
- `id_client` (FK, nullable si la vente n'est pas rattachee a un client identifie)

#### `lignes_vente`

- `id_ligne_vente` (PK)
- `quantite`
- `prix_unitaire_ht`
- `taux_tva`
- `remise` (nullable)
- `id_vente` (FK)
- `id_produit` (FK, nullable si aucun catalogue produit n'est gere)

#### `produits` (uniquement si un catalogue est gere)

- `id_produit` (PK)
- `reference_interne` (unique)
- `designation`
- `actif`

Si les ventes detaillees sont mises en place, les indicateurs d'achat du client
devront etre calcules depuis ces ventes plutot que maintenus en double.

## Zone d'analyse — pseudonymisee, acces limite

### `clients_analyse` — table P6

- `id_client_pseudo` (PK, pseudonyme HMAC genere a partir de l'e-mail)
- `tranche_age`
- `nb_achats`
- `montant_total_eur`
- `id_canal` (facultatif, seulement si necessaire a l'analyse)

La table est reconstruite par P6 pour l'application. Elle ne contient ni nom,
ni e-mail, ni telephone, ni adresse, ni commentaire, et ne comporte aucune cle
etrangere directe vers `clients`. Le secret HMAC est garde hors du depot, dans
`.env` ou `st.secrets`.

Cette table reste pseudonymisee, et non anonyme : elle contient des donnees
personnelles et doit rester protegee.

## Agregats anonymes — conservation des statistiques P4

Le brief demande de conserver des statistiques globales sur les clients inactifs
apres la suppression de leurs donnees identifiantes. Cette zone est une solution
de mise en oeuvre ; le brief n'impose ni son nom exact ni un acces public.

### `statistiques_anonymes`

- `id_statistique` (PK)
- `periode` (nullable)
- `tranche_age` (nullable)
- `id_canal` (FK, nullable)
- `nb_clients`
- `nb_achats`
- `montant_total_eur`

Les lignes representent des groupes agreges, jamais des clients individuels.
Aucun identifiant client ou pseudonyme n'y est conserve. Les petits effectifs
sont supprimes ou regroupes pour prevenir la reidentification. La table n'est
pas publique par defaut.

## Regles de conception retenues

- La date de naissance source est utilisee temporairement par P2 pour calculer
  `tranche_age`, puis supprimee ; elle n'est pas conservee dans le modele cible.
- `id_civilite`, `id_adresse` et `id_canal` sont facultatifs dans `clients`.
- Les coordonnees et commentaires sont separes de la fiche client pour permettre
  plusieurs valeurs et historiser les commentaires.
- Une tentative de connexion n'est jamais reliee directement a `users` et ne
  cree pas de compte, meme si l'identifiant saisi est inconnu.
- Les clients et prospects inactifs sont conserves trois ans depuis le dernier
  contact emanant de la personne ; au-dela, les donnees identifiantes sont
  supprimees et seuls des agregats anonymes utiles sont gardes.
- Les journaux de connexion sont conserves un an.
- Ne pas ajouter de `reference_externe` sans systeme source externe identifie.
