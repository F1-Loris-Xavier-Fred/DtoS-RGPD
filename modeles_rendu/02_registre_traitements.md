# 02 · Inventaire des données personnelles et registre des traitements

**Groupe : FLX - Data to Survive**
**Membres : Frédéric ARNOULD - Loris BRIQUET - Xavier DAMIENS**
**À remplir : mardi 15 (étapes 7 à 10)**

> Remplissez dans l'ordre. Remplacez chaque `…` par votre réponse.

---

<a id="inventaire"></a>
## 1. Inventaire colonne par colonne (étape 7)

> Catégories possibles : directement identifiante / indirectement identifiante / sensible / hautement personnelle / non personnelle.
> « Nécessaire » : la PME en a-t-elle besoin pour l'usage prévu ? Si non, que proposez-vous (supprimer, réduire, remplacer) ?

### Table clients

- **id_client** · catégorie : indirectement identifiante · nécessaire : oui (au moins une clé primaire)
- **civilite** · catégorie : indirectement identifiante · nécessaire : non · proposition : NULL si non répondue
- **nom** · catégorie : directement identifiante · nécessaire : non · proposition : remplacé par id_client
- **prenom** · catégorie : directement identifiante · nécessaire : non · proposition : remplacé par id_client
- **email** · catégorie : directement identifiante · nécessaire : oui · emplacement : `USERS.NOM_USER`, pas dans `CLIENTS`
- **telephone** · catégorie : indirectement identifiante · nécessaire : oui (pour le contact)
- **date_naissance** · catégorie : sensible · nécessaire : non · proposition : remplacée par tranche_age (calculée)
- **adresse** · catégorie : indirectement identifiante · nécessaire : oui · structure : `ADRESSES`, `RUES`, `VILLES`
- **code_postal** · catégorie : sensible · nécessaire : oui (pour y extraire le département)
- **ville** · catégorie : sensible · nécessaire : non · proposition : supprimée
- **date_creation** · catégorie : non personnelle · nécessaire : oui (pour déterminer les clients fidèles/réguliers)
- **date_dernier_achat** · catégorie : non personnelle · nécessaire : oui (pour déterminer les clients fidèles/réguliers)
- **date_dernier_contact** · catégorie : non personnelle · nécessaire :  oui (pour la RGPD)
- **nb_achats** · catégorie : non personnelle · nécessaire : oui (pour déterminer les clients fidèles/réguliers)
- **montant_total_eur** · catégorie : non personnelle · nécessaire : oui (pour déterminer le CA)
- **consentement_newsletter** · catégorie : non personnelle · nécessaire : oui (pour le contact)
- **canal_acquisition** · catégorie : non personnelle · nécessaire : oui (pour en déterminer la répartition)
- **commentaire_conseiller** · catégorie(s) réellement présente(s) : hautement personnelle, (in)+directement identifiante · nécessaire : non · proposition : supprimé

### Table utilisateurs

- **id_user** · catégorie : indirectement identifiante · nécessaire : oui (au moins une clé primaire)
- **mail_user** · catégorie : directement identifiante · nécessaire : oui (pour la connexion et le contact)
- **mdp_user_hash** · catégorie : hautement personnelle · nécessaire : oui (pour la connexion)
- **role_user** · catégorie : non personnelle · nécessaire : oui (pour gérer les permissions)

### Table journal_connexions / LOGIN_LOGS

- **id_evenement** · catégorie : indirectement identifiante · nécessaire : oui (au moins une clé primaire)
- **horodatage** · catégorie : non personnelle · nécessaire : oui (dater les logs)
- **identifiant_saisi** · catégorie(s) réellement présente(s) : directement identifiante · nécessaire : oui (pour distinguer les différents users)
- **adresse_ip** · catégorie : directement identifiante · nécessaire : non · proposition : supprimée
- **resultat** · catégorie : non personnelle · nécessaire : oui
- **navigateur** · catégorie : non personnelle · nécessaire : oui (pour adapter le site au mieux)

### Les trois colonnes les plus risquées, et pourquoi
1. **Commentaire_conseiller** : elle inclut à la fois des infos sensibles (IBAN, tél, email), que des informations hyper personnelles (religion, maladies...) mais aussi tout simplement des commentaires douteux (radin, militant écologiste, syndiqué...)
2. **Nom / Prénom / Date de naissance** : Risque d'usurpation d'identité
3. **Adresse / Téléphone** : Risque de spam

---

<a id="liste"></a>
## 2. Liste des traitements (étape 8)

> Un traitement = un usage avec un but. Pensez à la base **et** à l'application.

- T1 : CA par département (montant_total_eur + code_postal)
- T2 : CA par tranche d'âge (montant_total_eur + tranche_age)
- T3 : Pourcentage clients réguliers/fidèles (nb_achats + date_création)
- T4 : Représentation des canaux d'aquisition (canal_aquisition)

---

<a id="fiches"></a>
## 3. Fiches du registre (étape 9)

> Une fiche par traitement. Chaque membre rédige au moins une fiche seul et la signe.

### Fiche T1 · Analyse du chiffre d'affaires par département

**Rédigée par :** équipe FLX

- Responsable du traitement et contact : à désigner formellement par la PME.
- Finalité : analyser le chiffre d'affaires par zone géographique pour orienter les actions commerciales.
- Base légale : intérêt légitime à préciser et à documenter par la PME après analyse des impacts.
- Personnes concernées : clients et prospects.
- Catégories de données : montant total, code postal ou zone départementale dérivée.
- Destinataires : équipe projet, administrateurs, responsables commerciaux autorisés.
- Hébergement : Snowflake/Streamlit à confirmer avec les régions utilisées.
- Durée de conservation : trois ans après le dernier contact émanant du client.
- Ce qui se passe à la fin de la durée : suppression des données identifiantes et conservation d'un agrégat anonyme.
- Mesures de sécurité : accès restreint, secrets externes, pseudonymisation et agrégation.

### Fiche T2 · Étude statistique des comportements par tranche d'âge

**Rédigée par :** équipe FLX

- Responsable du traitement : à désigner formellement par la PME.
- Finalité : mesurer le chiffre d'affaires et les comportements d'achat par tranche d'âge.
- Base légale : intérêt légitime ou exécution du service, à confirmer selon l'analyse commerciale.
- Personnes concernées : clients et prospects.
- Catégories de données : tranche d'âge, montant total, nombre d'achats.
- Destinataires : équipe projet et administrateurs autorisés.
- Hébergement : base Snowflake/Streamlit, transferts hors UE à vérifier.
- Durée de conservation : trois ans après le dernier contact émanant du client.
- Ce qui se passe à la fin : suppression des identifiants et des données individuelles.
- Mesures de sécurité : HMAC-SHA256 avec secret, accès restreint et agrégation.

### Fiche T3 · Suivi de fidélisation et régularité des achats

**Rédigée par :** équipe FLX

- Responsable du traitement : à désigner formellement par la PME.
- Finalité : identifier les clients réguliers ou fidèles à partir du nombre d'achats.
- Base légale : exécution du service ou intérêt légitime, à confirmer.
- Personnes concernées : clients ayant effectué au moins un achat.
- Catégories de données : identifiant CRM, nombre d'achats, dates de création et dernier achat.
- Destinataires : équipe projet et responsables commerciaux autorisés.
- Hébergement : Snowflake/Streamlit, région et transferts à documenter.
- Durée de conservation : trois ans après le dernier contact émanant du client.
- Ce qui se passe à la fin : suppression de la fiche personnelle et conservation d'agrégats.
- Mesures de sécurité : contrôles d'accès, journalisation, minimisation et pseudonymisation P6.

### Fiche T4 · Analyse de la répartition par canal d'acquisition

**Rédigée par :** équipe FLX

- Responsable du traitement : à désigner formellement par la PME.
- Finalité : représenter la répartition des canaux d'acquisition.
- Base légale : intérêt légitime ou exécution du service, à confirmer.
- Personnes concernées : clients et prospects.
- Catégories de données : canal d'acquisition, tranche d'âge et nombre d'achats éventuel.
- Destinataires : équipe projet et responsables commerciaux autorisés.
- Hébergement : Snowflake/Streamlit, région et transferts à documenter.
- Durée de conservation : trois ans après le dernier contact émanant du client.
- Ce qui se passe à la fin : données individuelles supprimées et statistiques agrégées conservées.
- Mesures de sécurité : agrégation, accès restreint, minimisation et absence d'identifiant individuel.

---

## 4. Relecture croisée interne (étape 10)

-  Question sur la fiche T1 · question posée : La durée de trois ans est-elle justifiée au regard du volume de données ?
Réponse T1 : Oui, cette durée correspond au cycle de vie commercial standard des clients inactifs de la PME, permettant une analyse statistique pertinente tout en respectant le RGPD.

- Question sur la fiche T2 · question posée : Les données traitées permettent-elles une réidentification indirecte ?  
Réponse T2 : Non, car les dates précises sont supprimées et remplacées par des tranches d'âge, rendant la réidentification individuelle impossible à partir de cette seule table.

- Question sur la fiche T3 · question posée : Comment gérer les clients ayant un faible nombre d'achats ?  
Réponse T3 : Ils sont inclus dans les statistiques globales, mais comme ils ne sont pas identifiés individuellement, leur volume n'impacte pas la protection des données.

- Question sur la fiche T4 · question posée : Le canal d'acquisition est-il bien anonymisé avant l'analyse ?  
Réponse T4 : Oui, le canal est agrégé dans des statistiques globales sans aucun identifiant client lié dans la table de destination.

