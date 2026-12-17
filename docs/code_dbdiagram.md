Table pays {
  id_pays varchar(2) [pk]
  nom_pays varchar(255) [not null]
}

Table circuits {
  id_circuit int [pk]
  ref_circuit varchar(255) [unique, not null]
  nom_circuit varchar(255) [not null]
  id_pays varchar(2) [not null]
}

Table pilotes {
  id_pilote int [pk]
  nom_pilote varchar(255) [not null]
  prenom_pilote varchar(255) [not null]
  id_pays varchar(2) [not null]
}

Table ecuries {
  id_ecurie int [pk]
  ref_ecurie varchar(255) [unique, not null]
  nom_ecurie varchar(255) [not null]
  code_couleur varchar(9) [not null]
  id_pays varchar(2) [not null]
}

Table saisons {
  id_saison int [pk]
  id_reglementation int
}

Table reglementations {
  id_reglementation int [pk]
  nom_ere varchar(255) [not null]
  caracteristiques varchar(255) [not null]
  annee_deb_regle int [not null]
  annee_fin_regle int
}

Table grand_prix {
  id_grand_prix int [pk]
  id_saison int [not null]
  id_circuit int [not null]
  nom_grand_prix varchar(255) [not null]
  date_grand_prix date [not null]
}

Table resultats_laps {
  id_grand_prix int [not null]
  id_pilote int [not null]
  id_lap int [not null]
  id_ecurie int [not null]
  id_statu int [not null]
  lap_time time
  lap_length float

  Indexes {
    (id_grand_prix, id_pilote, id_lap) [pk]
  }
}

Table status {
  id_statu int [pk]
  libelle_statu varchar(255) [not null]
}

Table utilisateurs {
  id_utilisateur int [pk, increment]
  mail_user varchar(255) [unique, not null]
  mdp_user_hash varchar(255) [not null]
  role_user varchar(255) [not null]
}

Table connexions {
  id_evenement varchar(10) [pk]
  horodatage timestamp [not null]
  identifiant_saisi varchar(254) [not null]
  adresse_ip varchar(45)
  resultat varchar(50)
  navigateur varchar(255)
}

Table villes {
  id_ville int [pk, increment]
  nom_ville varchar(100) [not null]
  code_postal varchar(5) [not null]

  Indexes {
    (nom_ville, code_postal) [unique]
  }
}

Table rues {
  id_rue int [pk, increment]
  nom_rue varchar(250) [not null]
  id_ville int [not null]
}

Table adresses {
  id_adresse int [pk, increment]
  num_adresse varchar(10) [not null]
  id_rue int [not null]
}

Table clients {
  id_client varchar(10) [pk]
  civilite varchar(30)
  nom_client varchar(250) [not null]
  prenom_client varchar(250) [not null]
  date_naissance date
  telephone varchar(20)
  date_creation date [not null]
  date_dernier_achat date
  date_dernier_contact date
  nb_achats int [not null, default: 0]
  montant_total_eur decimal(12,2) [not null, default: 0]
  consentement_newsletter boolean [not null, default: false]
  canal_acquisition varchar(50)
  id_adresse int [not null]
  id_utilisateur int [not null, unique]
  commentaire_conseiller text
}

Table clients_analyse {
  id_client varchar(64) [pk, note: 'HMAC-SHA256 de utilisateurs.mail_user, sans FK']
  tranche_age varchar(30) [not null]
  date_dernier_contact date
  nb_achats int
  montant_total_eur decimal(12,2)
  consentement_newsletter boolean [not null]
  canal_acquisition varchar(50)
}

Table statistiques_anonymes {
  id_statistique int [pk, increment]
  periode varchar(20)
  tranche_age varchar(30)
  canal_acquisition varchar(50)
  nb_clients int [not null]
  nb_achats int [not null]
  montant_total_eur decimal(12,2) [not null]
}

Ref: resultats_laps.id_statu > status.id_statu [update: no action, delete: no action]
Ref: pilotes.id_pays > pays.id_pays [update: no action, delete: no action]
Ref: ecuries.id_pays > pays.id_pays [update: no action, delete: no action]
Ref: circuits.id_pays > pays.id_pays [update: no action, delete: no action]
Ref: saisons.id_reglementation >? reglementations.id_reglementation [update: no action, delete: no action]
Ref: grand_prix.id_saison > saisons.id_saison [update: no action, delete: no action]
Ref: grand_prix.id_circuit > circuits.id_circuit [update: no action, delete: no action]
Ref: resultats_laps.id_grand_prix > grand_prix.id_grand_prix [update: no action, delete: no action]
Ref: resultats_laps.id_pilote > pilotes.id_pilote [update: no action, delete: no action]
Ref: resultats_laps.id_ecurie > ecuries.id_ecurie [update: no action, delete: no action]
Ref: clients.id_adresse > adresses.id_adresse [update: no action, delete: no action]
Ref: adresses.id_rue > rues.id_rue [update: no action, delete: no action]
Ref: rues.id_ville > villes.id_ville [update: no action, delete: no action]
Ref: utilisateurs.id_utilisateur -? clients.id_utilisateur [update: no action, delete: no action]