# MCD V1

```mermaid
erDiagram
    PAYS ||--o{ CIRCUIT : "situe"
    PAYS ||--o{ PILOTE : "associe"
    PAYS ||--o{ ECURIE : "associe"

    REGLEMENTATION o|--o{ SAISON : "s'applique a"
    SAISON ||--o{ GRAND_PRIX : "comprend"
    CIRCUIT ||--o{ GRAND_PRIX : "accueille"

    GRAND_PRIX ||--o{ RESULTAT_LAP : "concerne"
    PILOTE ||--o{ RESULTAT_LAP : "realise"
    ECURIE ||--o{ RESULTAT_LAP : "engage"
    STATUS ||--o{ RESULTAT_LAP : "qualifie"

    UTILISATEUR o|--o{ TENTATIVE_CONNEXION : "effectue"

    PAYS {
        identifiant id_pays
        attribut nom_pays
    }

    CIRCUIT {
        identifiant id_circuit
        attribut ref_circuit
        attribut nom_circuit
    }

    PILOTE {
        identifiant id_pilote
        attribut nom_pilote
        attribut prenom_pilote
        attribut nationality
    }

    ECURIE {
        identifiant id_ecurie
        attribut ref_ecurie
        attribut nom_ecurie
        attribut code_couleur
    }

    REGLEMENTATION {
        identifiant id_reglementation
        attribut nom_ere
        attribut caracteristiques
        attribut annee_deb_regle
        attribut annee_fin_regle
    }

    SAISON {
        identifiant id_saison
    }

    GRAND_PRIX {
        identifiant id_grand_prix
        attribut nom_grand_prix
        attribut date_grand_prix
    }

    STATUS {
        identifiant id_statu
        attribut libelle_statu
    }

    RESULTAT_LAP {
        attribut numero_tour
        attribut lap_time
        attribut lap_length
    }

    UTILISATEUR {
        identifiant id_user
        attribut nom_user
        attribut mot_de_passe_hash
        attribut role
    }

    TENTATIVE_CONNEXION {
        identifiant id_evenement
        attribut date_tentative
        attribut identifiant_saisi
        attribut statut
        attribut motif
    }
```

## MCD V2 — Data to Survive et CRM/RGPD

Ce MCD rassemble le modele F1 existant et les entites ajoutees pour le CRM et
le traitement RGPD. Les ventes detaillees sont une extension cible, a mettre en
place uniquement lorsqu'une source fournit les transactions reelles.

```mermaid
erDiagram
    %% Donnees F1 existantes
    PAYS ||--o{ CIRCUIT : situe
    PAYS ||--o{ PILOTE : nationalite
    PAYS ||--o{ ECURIE : pays_origine
    REGLEMENTATION o|--o{ SAISON : s_applique_a
    SAISON ||--o{ GRAND_PRIX : comprend
    CIRCUIT ||--o{ GRAND_PRIX : accueille
    GRAND_PRIX ||--o{ RESULTAT_LAP : comporte
    PILOTE ||--o{ RESULTAT_LAP : realise
    ECURIE ||--o{ RESULTAT_LAP : engage
    STATUS ||--o{ RESULTAT_LAP : qualifie

    %% Donnees privees CRM et RGPD
    VILLE ||--o{ RUE : comprend
    RUE ||--o{ ADRESSE : situe
    ADRESSE o|--o{ CLIENT : est_adressee
    CIVILITE o|--o{ CLIENT : caracterise
    CANAL_ACQUISITION ||--o{ CLIENT : acquisition
    CLIENT ||--o{ COORDONNEE_CLIENT : possede
    CLIENT ||--o{ COMMENTAIRE_CLIENT : concerne
    UTILISATEUR o|--o{ COMMENTAIRE_CLIENT : redige
    CLIENT o|--o| UTILISATEUR : possede_un_compte
    UTILISATEUR o|--o{ TENTATIVE_CONNEXION : effectue

    %% Ventes detaillees, si les donnees transactionnelles existent
    CLIENT o|--o{ VENTE : effectue
    VENTE ||--|{ LIGNE_VENTE : contient
    PRODUIT o|--o{ LIGNE_VENTE : concerne

    %% Sorties d'analyse separees des donnees privees
    CANAL_ACQUISITION o|--o{ CLIENT_ANALYSE : categorise
    CANAL_ACQUISITION o|--o{ STATISTIQUE_ANONYME : ventile

    PAYS {
        identifiant id_pays
        attribut nom_pays
    }

    CIRCUIT {
        identifiant id_circuit
        attribut ref_circuit
        attribut nom_circuit
    }

    PILOTE {
        identifiant id_pilote
        attribut nom_pilote
        attribut prenom_pilote
    }

    ECURIE {
        identifiant id_ecurie
        attribut ref_ecurie
        attribut nom_ecurie
        attribut code_couleur
    }

    REGLEMENTATION {
        identifiant id_reglementation
        attribut nom_ere
        attribut caracteristiques
        attribut annee_deb_regle
        attribut annee_fin_regle
    }

    SAISON {
        identifiant id_saison
    }

    GRAND_PRIX {
        identifiant id_grand_prix
        attribut nom_grand_prix
        attribut date_grand_prix
    }

    STATUS {
        identifiant id_statu
        attribut libelle_statu
    }

    RESULTAT_LAP {
        attribut numero_tour
        attribut lap_time
        attribut lap_length
    }

    CIVILITE {
        identifiant id_civilite
        attribut libelle
        attribut actif
    }

    CANAL_ACQUISITION {
        identifiant id_canal
        attribut libelle
        attribut actif
    }

    VILLE {
        identifiant id_ville
        attribut nom_ville
    }

    RUE {
        identifiant id_rue
        attribut nom_rue
    }

    ADRESSE {
        identifiant id_adresse
        attribut numero
        attribut code_postal
    }

    CLIENT {
        identifiant id_client
        attribut nom
        attribut prenom
        attribut tranche_age
        attribut date_creation
        attribut date_dernier_achat
        attribut date_dernier_contact
        attribut nb_achats
        attribut montant_total_eur
        attribut consentement_newsletter
    }

    COORDONNEE_CLIENT {
        identifiant id_coordonnee
        attribut type_coord
        attribut valeur
        attribut principale
    }

    COMMENTAIRE_CLIENT {
        identifiant id_commentaire
        attribut contenu_nettoye
        attribut date_commentaire
    }

    UTILISATEUR {
        identifiant id_user
        attribut nom_user
        attribut mdp_user_hash
        attribut role_user
    }

    TENTATIVE_CONNEXION {
        identifiant id_evenement
        attribut horodatage
        attribut identifiant_saisi
        attribut adresse_ip
        attribut resultat
        attribut navigateur
    }

    VENTE {
        identifiant id_vente
        attribut date_vente
        attribut statut
        attribut montant_ht
        attribut montant_tva
        attribut montant_ttc
    }

    LIGNE_VENTE {
        identifiant id_ligne_vente
        attribut quantite
        attribut prix_unitaire_ht
        attribut taux_tva
        attribut remise
    }

    PRODUIT {
        identifiant id_produit
        attribut reference_interne
        attribut designation
        attribut actif
    }

    CLIENT_ANALYSE {
        identifiant id_client_pseudo
        attribut tranche_age
        attribut nb_achats
        attribut montant_total_eur
    }

    STATISTIQUE_ANONYME {
        identifiant id_statistique
        attribut periode
        attribut tranche_age
        attribut nb_clients
        attribut nb_achats
        attribut montant_total_eur
    }
```

### Points de lecture du MCD V2

- `UTILISATEUR` regroupe les comptes existants de l'application et les comptes
  CRM eventuellement lies a un client.
- Une tentative avec un identifiant inconnu n'a pas d'utilisateur associe ;
  le lien vers `UTILISATEUR` est donc facultatif.
- Un resultat de tour est identifie par le Grand Prix, le pilote et le numero
  de tour, comme dans la cle composee du modele physique existant.
- Une adresse peut etre partagee par plusieurs clients ; chaque client a au plus
  une adresse actuelle.
- Un client peut avoir plusieurs coordonnees et commentaires. L'auteur d'un
  commentaire peut etre inconnu pour les imports historiques.
- `CLIENT_ANALYSE` est pseudonymisee et n'a aucun lien direct vers `CLIENT`.
  La pseudonymisation ne rend pas les donnees anonymes.
- `STATISTIQUE_ANONYME` ne doit contenir que des agregats ne permettant pas
  d'identifier un client.
- Les ventes detaillees ne sont pas generees a partir des seuls agregats du CRM.