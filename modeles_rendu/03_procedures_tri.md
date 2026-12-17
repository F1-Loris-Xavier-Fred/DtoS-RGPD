# 03 · Procédures de tri RGPD

**Groupe : FLX - Data to Survive**
**Membres : Frédéric ARNOULD - Loris BRIQUET - Xavier DAMIENS**
**À remplir : mercredi 16 (étape 11) et jeudi 17 (étapes 13 et 14)**

> Remplissez dans l'ordre. Remplacez chaque `…` par votre réponse.

---

<a id="procedures"></a>
## 1. Les procédures (étape 11)

> Règle appliquée : supprimer / masquer / anonymiser / pseudonymiser / modifier. Soyez précis : quelles colonnes, quelles lignes.

### P1 · Doublons

**Codée par :** à attribuer
- Ce que la procédure détecte : plusieurs fiches pouvant désigner la même personne.
- Critère utilisé pour dire « même personne » : e-mail normalisé dans `USERS`, puis nom, prénom et date de naissance si l'e-mail est absent.
- Pourquoi pas le nom et le prénom : ils peuvent être identiques pour deux personnes différentes.
- Quelle fiche on garde, et pourquoi : la première fiche pour éviter une perte arbitraire ; les cas incertains doivent être validés manuellement.
- Règle appliquée : supprimer les doublons après conservation d'une fiche de référence.
- Justification RGPD : limiter les copies inutiles de données personnelles.
- Automatique ou manuelle : automatique pour les correspondances fiables, manuelle pour les cas incertains.
- Fréquence : à chaque import CRM.
- Fonction du script : `p1_doublons`

### P2 · Minimisation

**Codée par :** à attribuer
- Ce que la procédure détecte : date de naissance et consentements invalides.
- Tranches d'âge choisies : `0-14`, `15-24`, `25-34`, `35-44`, `45-54`, `55-64`, `65+`.
- Règle appliquée à la date de naissance : calculer `tranche_age`, supprimer `date_naissance`.
- Règle appliquée aux consentements : consentement vide ou mineur de moins de 15 ans → `non`.
- Justification RGPD : la date de naissance exacte n'est pas nécessaire pour les analyses demandées.
- Automatique ou manuelle : automatique.
- Fréquence : à chaque import, puis rejouable sans nouvelle modification.
- Fonction du script : `p2_minimisation`

### P3 · Commentaires

**Codée par :** Loris
- Ce qui est masqué (et le motif utilisé) : e-mails, numéros de téléphone et IBAN.
- Ce qui est supprimé (et la liste de mots utilisée) : commentaires contenant des mots sensibles ou des jugements excessifs.
- Pourquoi masquer dans un cas et supprimer dans l'autre : par ex les emails secondaires peuvent nous être utiles mais restent des infos personnelles donc on les masque. Tout le reste, ce dont on a pas besoin, on peut le supprimer
- Justification RGPD : Protection des données (hyper) personnelles dans les tables publiques
- Automatique ou manuelle : automatique pour les motifs, validation manuelle des faux positifs.
- Fréquence : à chaque import.
- Fonction du script : `p3_commentaires`

### P4 · Clients et prospects inactifs

**Codée par :** Loris
- Colonne de date utilisée : `date_dernier_contact`, car la règle mesure le dernier contact émanant du client.
- Date limite calculée pour le 14/12/2026 : 14/12/2023.
- Ce qui est supprimé : fiches inactives depuis plus de trois ans et comptes associés devenus inutiles.
- Ce qui est conservé : agrégats dans `statistiques_anonymes`, sans identifiant individuel.
- Pourquoi ce qui est conservé est réellement anonyme : aucune ligne par client, aucun ID, nom, e-mail, adresse ou HMAC.
- Justification RGPD : Protection des données personnelles dans les tables publiques
- Automatique ou manuelle : automatique avec contrôle mensuel des agrégats.
- Fréquence : mensuelle.
- Fonction du script : `p4_inactifs`

### P5 · Journal des connexions

**Codée par :** à attribuer
- Ce qui est supprimé : événements antérieurs à un an.
- Ce qui est masqué : e-mails et téléphones saisis dans `identifiant_saisi`, avec les motifs définis.
- Ce qui est conservé malgré tout, et pourquoi (sécurité) : horodatage, résultat et navigateur pour la traçabilité des tentatives.
- Justification RGPD : minimisation du journal tout en conservant les éléments nécessaires à la sécurité.
- Automatique ou manuelle : automatique.
- Fréquence : mensuelle.
- Fonction du script : `p5_journal`

### P6 · Table d'analyse pseudonymisée

**Codée par :** à attribuer
- Colonnes gardées : HMAC, tranche d'âge, date du dernier contact, nombre d'achats, montant total, consentement newsletter et canal d'acquisition.
- Colonnes retirées : nom, prénom, e-mail, téléphone, adresse, civilité inutile, commentaire et date de naissance.
- Méthode de pseudonymisation : HMAC-SHA256 de `USERS.NOM_USER` avec un secret en environnement.
- Où est rangé le secret : `SEL_PSEUDO` dans `.env` ou `st.secrets`, jamais dans le dépôt.
- Cette table est-elle anonyme ? Non : elle reste pseudonymisée avec la clé de HMAC.
- Quelle page de l'application lit cette table : aucune actuellement ; à connecter à une page d'analyse ou documenter comme sortie disponible.
- Fréquence : après P1 à P5 et à chaque nouvelle extraction des données.
- Fonction du script : `p6_pseudonymisation`

---

<a id="preuves"></a>
## 2. Preuves (étape 13)

### Commande exécutée
$env:SEL_PSEUDO="secret-local-ne-pas-versionner"
python scripts/tri_rgpd.py --base data/projet.db --date 2026-12-14

La base locale et le secret ne sont pas versionnés.

### Sortie du premier passage (copiez-la)

```
P1 doublons supprimés                                 45 ligne(s)
P2 dates de naissance remplacées                    1200 ligne(s)
P2 consentements invalides retirés                   535 ligne(s)
P3 commentaires vidés                                 11 ligne(s)
P3 commentaires masqués                              172 ligne(s)
P4 clients inactifs anonymisés                       357 ligne(s)
P5 événements trop anciens supprimés                1950 ligne(s)
P5 saisies masquées                                 1298 ligne(s)
P6 table clients_analyse recréée                     843 ligne(s)
```

### Sortie du second passage (copiez-la)

```
P1 doublons supprimés                                  0 ligne(s)
P2 date de naissance déjà remplacée                    0 ligne(s)
P3 commentaires vidés                                  0 ligne(s)
P3 commentaires masqués                                  0 ligne(s)
P4 clients inactifs anonymisés                           0 ligne(s)
P5 événements trop anciens supprimés                    0 ligne(s)
P5 saisies masquées                                      0 ligne(s)
P6 table clients_analyse recréée                     843 ligne(s)
```

### Contrôle par procédure (avant → après, échantillon vérifié, faux positifs, oublis)

- **P1** · avant : 1245 fiches · après : 1200 fiches · échantillon : à vérifier manuellement sur les doublons supprimés · faux positifs : non mesurés · oublis : non mesurés
- **P2** · avant : 1245 dates de naissance dans le CSV · après : colonne supprimée dans `clients` · échantillon : à vérifier sur 10 lignes · faux positifs : non mesurés · oublis : non mesurés
- **P3** · avant : commentaires CRM avec données personnelles ou sensibles · après : 11 commentaires vidés et 172 commentaires masqués · échantillon : 10 lignes modifiées et 10 lignes non modifiées à vérifier · faux positifs : non mesurés · oublis : non mesurés
- **P4** · avant : 357 fiches inactives supprimées · après : les fiches ne sont plus dans `clients` · échantillon : 10 lignes à vérifier · faux positifs : non mesurés · oublis : non mesurés
- **P5** · avant : 3272 événements · après : 1322 événements conservés · 1950 événements supprimés · échantillon : 10 lignes à vérifier · faux positifs : non mesurés · oublis : non mesurés
- **P6** · lignes : 843 · colonnes : HMAC, tranche d'âge, date du dernier contact, nombre d'achats, montant, consentement et canal · vérification : aucune colonne directement identifiante ni FK vers `clients`

### Extrait de la table `journal_tri` après les deux passages

```
P1 doublons supprimés                                 45
P2 dates de naissance remplacées                    1200
P2 consentements invalides retirés                   535
P3 commentaires vidés                                 11
P3 commentaires masqués                              172
P4 clients inactifs anonymisés                       357
P5 événements trop anciens supprimés                1950
P5 saisies masquées                                 1298
P6 table clients_analyse recréée                     843

P1 doublons supprimés                                  0
P2 date de naissance déjà remplacée                    0
P3 commentaires vidés                                  0
P3 commentaires masqués                                0
P4 clients inactifs anonymisés                         0
P5 événements trop anciens supprimés                   0
P5 saisies masquées                                    0
P6 table clients_analyse recréée                     843
```

### Limites du script et améliorations proposées
- P1 repose sur un e-mail normalisé puis sur nom/prénom/date de naissance ; les homonymes ou les identifiants incomplets peuvent nécessiter une validation manuelle.
- P3 utilise une liste de mots imparfaite ; les faux positifs et les faux négatifs doivent être mesurés sur un échantillon.
- P4 ne conserve que des agrégats par tranche d'âge et canal ; ils doivent rester suffisamment agrégés pour ne pas permettre une réidentification.
- P5 masque les e-mails et téléphones saisies mais ne garantit pas le masquage de tous les formats non rencontrés.
- P6 reste pseudonymisé : l'éventuelle clé HMAC doit rester secrète et limitée aux traitements autorisés.

---

<a id="planification"></a>
## 3. Planification (étape 14)

### Rythme et responsabilités
- À chaque import de nouvelles données, on lance : P1, P2, P3, P5 et P6 ; P4 est relancé selon sa règle temporelle.
- Chaque semaine / chaque mois, on lance : P4 chaque mois et P5 chaque mois ; P2/P3/P6 après chaque import.
- Ce qui reste manuel : validation des doublons incertains, échantillonnage P3, contrôle des faux positifs et faux négatifs.
- Qui est prévenu si le script échoue : membre responsable du traitement des données, puis l'équipe.
- Bonus · outil de planification utilisé : planificateur Windows ou GitHub Actions ; configuration à ajouter et tester avant production.
