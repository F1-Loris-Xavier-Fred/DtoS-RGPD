# 04 · Note de veille réglementaire

**Groupe : FLX - Data to Survive**
**Membres : Frédéric ARNOULD - Loris BRIQUET - Xavier DAMIENS**
**À remplir : jeudi 17 après-midi (étape 15)**
**Thématique : les règles de la PME sont-elles conformes, et où sont hébergées nos données ?**

> Cette note est lue par la direction. Phrases courtes, titres clairs, liens explicites.

---

## 1. Sources

> Au moins 4 sources, dont la CNIL. Copiez le bloc pour chaque source.

### Source 1
- Titre et lien : [Guide sur les durées de conservation — CNIL](https://www.cnil.fr/fr/les-durees-de-conservation-des-donnees)
- Auteur ou organisme : CNIL
- Date de consultation : 17/12/2026
- Pourquoi elle est fiable : autorité française indépendante chargée de veiller au respect du RGPD
- Confirmée par quelle autre source : RGPD, article 5, réduction des données et limitation de la conservation

### Source 2
- Titre et lien : [RGPD : les principes fondamentaux — CNIL](https://www.cnil.fr/fr/reglement-europeen-protection-donnees)
- Auteur ou organisme : CNIL
- Date de consultation : 17/12/2026
- Pourquoi elle est fiable : synthèse officielle des principes du RGPD
- Confirmée par quelle autre source : règlement européen 2016/679

### Source 3
- Titre et lien : [Mineurs en ligne — CNIL](https://www.cnil.fr/fr/les-conseils-pour-proteger-les-donnees-personnelles-des-mineurs)
- Auteur ou organisme : CNIL
- Date de consultation : 17/12/2026
- Pourquoi elle est fiable : autorité officielle française sur la protection des données
- Confirmée par quelle autre source : article 8 du RGPD et droit français applicable

### Source 4
- Titre et lien : [Règlement européen 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- Auteur ou organisme : Union européenne, Journal officiel
- Date de consultation : 17/12/2026
- Pourquoi elle est fiable : texte juridique faisant directement foi
- Confirmée par quelle autre source : synthèses officielles de la CNIL

---

## 2. Ce que disent les sources

### Durée de conservation des clients et prospects
- Ce que recommande la source : définir une durée proportionnée au but et supprimer ou anonymiser les données à la fin.
- Point de départ de la durée : dernier contact émanant du client, selon la règle du brief.
- La règle de la PME est-elle conforme : trois ans après ce contact paraît documentée, mais sa justification devra être validée avec les usages réellement nécessaires.

### Durée de conservation des journaux de connexion
- Ce que recommande la source : les durées doivent être justifiées par la sécurité, la lutte contre la fraude ou les obligations applicables.
- La règle de la PME est-elle conforme : la durée d'un an est compatible si elle est limitée à ce besoin et si les identifiants sont masqués ou minimisés.

### Consentement des mineurs
- Âge retenu en France : moins de 15 ans → consentement du titulaire de l'autorité parentale.
- Conséquence pour la newsletter : un consentement vide vaut non ; P2 doit invalider tout consentement d'un mineur de moins de 15 ans.

### Hébergement de notre application et de notre base
- Hébergeur de l'application : à vérifier selon la plateforme de déploiement Streamlit utilisée.
- Pays ou région d'hébergement : non vérifié dans le dépôt ; consulter les paramètres de Snowflake et du fournisseur d'hébergement.
- Transfert hors UE : à confirmer depuis les régions de Snowflake et Streamlit.
- Ce que cela implique : si des données sont hébergées hors UE, documenter la base juridique et les garanties du transfert.

### Licence de notre jeu de données ouvert
- TracingInsights RaceData : licence CC0-1.0, indiquée dans le brief du dépôt.
- F1DB : licence CC-BY-4.0, attribution requise.
- Country List : vérifier la licence exacte avant diffusion ou redistribution.
- Notre usage est-il autorisé : il faut conserver les mentions d'attribution pour les données soumises à CC-BY-4.0 et ne pas présenter les données fictives du CRM comme réelles.

---

## 3. Recommandations pour le produit

1. Conserver `date_naissance` uniquement jusqu'à P2, puis supprimer cette colonne et conserver `tranche_age`.
2. Conserver les anciens clients uniquement sous forme d'agrégats réellement anonymes, sans HMAC ni identifiant individuel.
3. Réduire la journalisation, garder l'horodatage et le résultat nécessaires à la sécurité, et masquer les identifiants saisis.
4. Vérifier les régions d'hébergement Snowflake et Streamlit avant de conclure sur les transferts hors UE.

---

## 4. Continuer la veille

### Organisation de la veille
- Outil d'agrégation choisi : alertes par mots-clés ou abonnements aux publications officielles CNIL et EUR-Lex.
- Pourquoi cet outil est adapté : les sources visées publient peu fréquemment et exigent des références officieuses vérifiables.
- Rythme de veille proposé : mensuel, puis après toute modification de plateforme ou de durée de conservation.
- Format de partage des synthèses : une courte note avec source, date, changement réglementaire, impact sur le produit et action.
