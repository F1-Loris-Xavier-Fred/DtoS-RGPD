# 05 · Audit RGPD croisé

**Groupe : FLX - Data to Survive**
**Membres : Frédéric ARNOULD - Loris BRIQUET - Xavier DAMIENS**
**Lien du dépôt audité :** dépôt local Data to Survive / audit croisé à renseigner avec le dépôt du groupe reçu
**À remplir : vendredi 18 matin (étape 16), puis à copier dans une issue GitHub du groupe audité**

> Vous jouez le DPO. Pour chaque point : constaté (oui / non / partiel) et la preuve (fichier, ligne, commande, capture). Pas de preuve = « non ».

---

## 1. Secrets

- Le fichier `.gitignore` exclut `.env` et `secrets.toml` · constaté : oui · preuve : `.gitignore`
- Résultat de l'historique Git sur les secrets · constaté : non vérifié · preuve : audit Git interdit ou non demandé dans cette session
- Le script s'arrête proprement si le secret est absent · constaté : oui · preuve : `scripts/tri_rgpd.py`, contrôle `SEL_PSEUDO`

## 2. Base et documentation

- Le modèle MERISE contient CLIENT, UTILISATEUR, CONNEXION · constaté : oui · preuve : `docs/mcd.md`
- Les cardinalités sont justifiées · constaté : partiel · preuve : relation utilisateur-client sans lien connexion-utilisateur documentée dans `docs/mcd.md`
- La base se recrée depuis zéro avec les scripts du dépôt · constaté : partiel · preuve : `sql/snowflake_init.sql` existe, mais son exécution Snowflake reste à confirmer
- Le dictionnaire couvre toutes les colonnes ajoutées · constaté : partiel · preuve : `docs/dictionnaire_tables.md` couvre les tables CRM/RGPD
- Chaque transformation dit quoi, pourquoi, combien, où · constaté : partiel · preuve : `modeles_rendu/03_procedures_tri.md` contient les règles ; les échantillons réels restent à documenter

## 3. Registre

- Nombre de traitements listés : au moins quatre · Il en manque : chaque fiche complète reste à rédiger
- Chaque fiche a une finalité, une base légale, une durée · constaté : partiel · preuve : `modeles_rendu/02_registre_traitements.md`
- L'hébergement et les transferts hors UE sont renseignés et vérifiés · constaté : partiel · preuve : `04_note_veille.md` indique que les régions doivent être vérifiées

## 4. Procédures de tri

- Les six procédures ont une règle, une justification et une fréquence · constaté : partiel · preuve : `modeles_rendu/03_procedures_tri.md`
- J'ai exécuté le script : sortie du premier passage · P1 45, P2 1200 dates et 535 consentements, P3 11 vides et 172 masqués, P4 357, P5 1950 anciens et 1298 masqués, P6 843
- Second passage : 0 ligne modifiée pour P1 à P5 · constaté : oui · preuve : sortie locale du second passage et `journal_tri`
- Il reste des téléphones, e-mails ou IBAN dans `commentaire_conseiller` (requête utilisée et résultat) : à vérifier sur les exports finaux par une requête d'échantillonnage
- Il reste des données sensibles dans `commentaire_conseiller` (exemple trouvé) : à vérifier sur l'échantillon après P3 ; 11 commentaires ont été vidés
- Il reste des dates de naissance ou des clients inactifs · constaté : date de naissance supprimée dans la base locale après P2 ; 357 fiches inactives supprimées par P4
- La table d'analyse ne contient ni nom, ni e-mail, ni téléphone · constaté : oui · preuve : `data/03_gold/clients_analyse.csv`, 843 lignes et 7 colonnes

## 5. Bilan

- Les trois points les plus graves, par ordre de priorité :
  1. Validation manquante des échantillons P1 à P5
  2. Hébergement Snowflake/Streamlit hors UE non vérifié
  3. Registre des traitements et fiches des quatre usages non terminés
- Ce que le groupe a particulièrement bien fait : séparation des données privées, pseudonymisées et agrégées ; utilisation d'un HMAC avec secret externe ; relance rejouable sur P1 à P5
- Votre avis de DPO : conforme avec réserves, tant que les preuves d'échantillonnage, les fiches du registre et les régions d'hébergement ne sont pas finalisées
