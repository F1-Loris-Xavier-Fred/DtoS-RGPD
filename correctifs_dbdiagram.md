# Corrections DBML V2

## Remplacer

**Probleme :** `serial` n'est pas le type de cle etrangere a reutiliser dans
cette base. Remplacer les definitions suivantes.

```dbml
Table utilisateurs {
  id_utilisateur int [pk, increment]
  mail_user varchar(254) [unique, not null]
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

**Probleme :** `horodatage` est encore `[unique]`. Deux tentatives peuvent avoir
le meme horodatage.

## Clients

- `email` existe deja dans `utilisateurs.mail_user` : ne pas le dupliquer.
- Ne pas ajouter `email` dans `clients`.
- Garder `commentaire_conseiller text`.
- Garder `id_utilisateur int [not null, unique]`.

## Adresses

**Probleme :** les cles `rues.id_ville` et `adresses.id_rue` sont des cles
etrangeres typées `serial`. `adresses` contient aussi `id_ville` alors qu'il
doit appartenir a `rues`.

```dbml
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
  nom_rue varchar(150) [not null]
  id_ville int [not null]
}

Table adresses {
  id_adresse int [pk, increment]
  num_adresse varchar(20)
  id_rue int [not null]
}
```

Retirer `id_ville` de `adresses`. Garder l'unicite `(nom_ville, code_postal)`.

## Clients analyse

**Probleme :** `id_client varchar(10)` contient encore un identifiant brut.
Remplacer la table par une pseudonymisation sans FK vers `clients`.

```dbml
Table clients_analyse {
  id_client varchar(64) [pk, note: 'HMAC-SHA256 de utilisateurs.mail_user']
  tranche_age varchar(30) [not null]
  nb_achats int
  montant_total_eur float
  consentement_newsletter boolean [not null]
  canal_acquisition varchar(50)
}
```

- Supprimer toute reference entre `clients_analyse` et `clients`.
- Ne pas conserver l'identifiant brut ni l'e-mail.

## References

**Probleme :** les premieres references pointent dans le mauvais sens. Dans
DBML, la colonne enfant precede `>` ou `<?` et pointe vers la cle primaire
parente.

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

Ref: rues.id_ville > villes.id_ville
Ref: adresses.id_rue > rues.id_rue
Ref: clients.id_adresse >? adresses.id_adresse
Ref: utilisateurs.id_utilisateur - clients.id_utilisateur
```
