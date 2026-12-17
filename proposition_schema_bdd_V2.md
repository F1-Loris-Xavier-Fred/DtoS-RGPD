# Corrections DBML V2

Remplacer `clients`, `utilisateurs` et `connexions` par ces definitions.

```dbml
Table clients {
  id_client varchar(10) [pk]
  civilite varchar(30) [note: 'Monsieur, Madame ou NULL']
  nom_client varchar(250) [not null]
  prenom_client varchar(250) [not null]
  email varchar(254) [unique, not null]
  telephone varchar(20)
  date_creation date [not null]
  date_dernier_achat date
  date_dernier_contact date
  id_adresse int
  commentaire_conseiller text
  id_utilisateur int [not null, unique, ref: - utilisateurs.id_utilisateur]
}

Table utilisateurs {
  id_utilisateur int [pk, increment]
  mail_connexion varchar(254) [unique, not null]
  mdp_user_hash varchar(255) [not null]
  role_user varchar(50) [not null]
}

Table connexions {
  id_evenement int [pk, increment]
  horodatage timestamp [not null]
  identifiant_saisi varchar(254) [not null]
  adresse_ip varchar(45)
  resultat varchar(50)
  navigateur varchar(255)
}
```

`clients_analyse` reste inchangee. Email client = mail de connexion. Pas de FK
pour `connexions`. P2 derive `tranche_age`, puis supprime `date_naissance`.

## Adresse

Garder `code_postal` dans `villes`; deplacer `id_ville` dans `rues`.
FK en `int`; `rues.nom_rue` non unique.

```dbml
Table villes {
  id_ville int [pk, increment]
  nom_ville varchar(100) [not null]
  code_postal varchar(5) [not null]
}

Table rues {
  id_rue int [pk, increment]
  nom_rue varchar(150) [not null]
  id_ville int [not null]
}

Table adresses {
  id_adresse int [pk, increment]
  num_adresse varchar(20)
  id_rue int [not null]
}

Ref: rues.id_ville > villes.id_ville
Ref: adresses.id_rue > rues.id_rue
Ref: clients.id_adresse >? adresses.id_adresse
```

Adresse client facultative. Un code postal par ville.

## Commentaires

Garder `commentaire_conseiller` dans `clients` ; ne pas creer `commentaires_clients`.

## `clients_analyse`

Champs de `crm_clients.csv` : `id_client` devient un HMAC de l'e-mail ;
`tranche_age` est calculee depuis `date_naissance`.

```dbml
Table clients_analyse {
  id_client varchar(64) [pk, note: 'HMAC-SHA256 de clients.email, sans FK']
  tranche_age varchar(30) [not null]
  nb_achats int
  montant_total_eur float
  consentement_newsletter boolean [not null]
  canal_acquisition varchar(50)
}
```

## References F1

Remplacer les references par celles-ci :
```dbml
Ref: resultats_laps.id_statu > status.id_statu
Ref: pilotes.id_pays > pays.id_pays
Ref: ecuries.id_pays > pays.id_pays
Ref: circuits.id_pays > pays.id_pays
Ref: saisons.id_reglementation >? reglementations.id_reglementation
Ref: grand_prix.id_saison > saisons.id_saison
Ref: grand_prix.id_circuit > circuits.id_circuit
Ref: resultats_laps.id_grand_prix > grand_prix.id_grand_prix
Ref: resultats_laps.id_pilote > pilotes.id_pilote
Ref: resultats_laps.id_ecurie > ecuries.id_ecurie
```

Garder `id_reglementation` nullable (SQL V1).

Ne pas ajouter `civilites`, `canaux_acquisition`, `coordonnees_clients` ni de
table de ventes sans source. P4 : statistiques globales anonymisees, non publiques.
