# S51 · Documenter la base et la mettre en conformité RGPD

**Semaine du 14 au 18 décembre 2026 · Phase 2 · Faire évoluer · Formateur : Ayoub**
**En groupe (vos groupes du projet « application d'analyse sécurisée »), validation individuelle**

## Sommaire

- [Page 1 · Contexte et compétences visées](#page-1)
- [Page 2 · Ce que vous recevez et les règles de la PME](#page-2)
- [Page 3 · Plan d'action jour par jour](#page-3)
- [Page 4 · Lundi : intégrer et documenter](#page-4)
- [Page 5 · Mardi : repérer les données personnelles, tenir le registre](#page-5)
- [Page 6 · Mercredi : écrire et programmer les procédures de tri](#page-6)
- [Page 7 · Jeudi : prouver, puis faire la veille](#page-7)
- [Page 8 · Vendredi : audit croisé, rendu, auto-évaluation](#page-8)

---

<a id="page-1"></a>
## Page 1 · Contexte et compétences visées

### La situation

Votre application est en ligne et la direction de votre PME est satisfaite. Elle veut maintenant y ajouter ses clients. Elle vous transmet un **extrait de son CRM** (le fichier où les conseillers notent tout sur les clients) et le **journal des connexions** à votre application.

Un problème : personne n'a jamais trié ce CRM. Le délégué à la protection des données (DPO) de la PME vient d'annoncer un **audit RGPD vendredi**. Il vérifiera quatre choses :

1. la base est documentée : on sait d'où vient chaque donnée et ce qu'on lui a fait ;
2. le registre des traitements liste **tous** les traitements de données personnelles de la base ;
3. des procédures de tri existent, avec leur fréquence ;
4. ces procédures fonctionnent vraiment.

Vendredi matin, c'est **un autre groupe** qui jouera le DPO et auditera votre dépôt.

### Compétences visées

**Référentiel Simplon (niveau 6)**

**C9 · Structurer une zone de données intermédiaire, dans le respect de la réglementation en vigueur.** Critères travaillés cette semaine :
- la modélisation respecte la méthode MERISE et couvre tout le périmètre des données prévues ;
- les scripts SQL sont versionnés et accessibles depuis un dépôt Git ;
- la documentation des schémas est formalisée dans un dictionnaire des données ;
- la documentation des transformations décrit la nature de chaque transformation réalisée ;
- le registre des traitements de données personnelles intègre l'ensemble des traitements impliqués dans la base ;
- les procédures de tri sont formalisées et assurent la conformité de la base avec le RGPD ;
- les procédures de tri détaillent les traitements de conformité (automatisés ou non) à appliquer et leur fréquence d'exécution.

**C3 · Réaliser une veille technique et réglementaire** (jeudi après-midi) : thématique liée à une réglementation mobilisée, sources fiables, outil d'agrégation adapté, synthèse accessible.

**Ancien référentiel WCS (semaine P14)** : C2.3 Structures de données et algorithmie en Python (**niveau 3 · Transposer**), C2.5 DataFrames avec pandas (**niveau 3 · Transposer**), C2.6 Nettoyer les données (**niveau 2 · Adapter**). La semaine mobilise aussi C2.7 (expressions régulières et anonymisation RGPD).

> **Validation individuelle.** Vendredi, chaque membre doit pouvoir expliquer n'importe quelle procédure de tri, y compris celle qu'il n'a pas codée.

---

<a id="page-2"></a>
## Page 2 · Ce que vous recevez et les règles de la PME

### Les fichiers

Dans le dossier `S51_rgpd` :

- `donnees/crm_clients.csv` : 1 245 fiches clients, séparateur `;`, encodage UTF-8
- `donnees/journal_connexions.csv` : 3 272 tentatives de connexion à votre application
- `modeles_rendu/` : les 5 fichiers à remplir, **numérotés dans l'ordre où vous les remplissez**
- `scripts/tri_rgpd.py` : le squelette du script de tri (mercredi)

Toutes les personnes de ces fichiers sont **fictives**. Les données sont volontairement mal tenues : c'est votre travail de trouver ce qui pose problème. **Ne regardez pas seulement les colonnes évidentes.**

### Ce que contient le CRM

`id_client`, `civilite`, `nom`, `prenom`, `email`, `telephone`, `date_naissance`, `adresse`, `code_postal`, `ville`, `date_creation`, `date_dernier_achat`, `date_dernier_contact`, `nb_achats`, `montant_total_eur`, `consentement_newsletter`, `canal_acquisition`, `commentaire_conseiller`

- `date_dernier_contact` : dernière fois que **le client** a contacté la PME (achat, demande de devis, appel entrant). Une relance envoyée par la PME ne compte pas.
- `nb_achats = 0` signifie que la personne est un **prospect** : elle n'a jamais acheté.

### Les règles fixées par la PME

Ces règles sont **données**. Jeudi, votre veille vérifiera si elles tiennent la route.

- **Date de référence** de la semaine : **14/12/2026**. Toutes vos règles de durée se calculent à partir de cette date, passée en paramètre au script (jamais « aujourd'hui » écrit en dur).
- **Clients et prospects** : conservés **3 ans après le dernier contact émanant de la personne**. Au-delà, plus aucune donnée identifiante ne doit rester dans la base. La direction veut garder des statistiques globales sur ces anciens clients.
- **Journal des connexions** : conservé **1 an**.
- **Date de naissance** : la direction n'a besoin que d'une **tranche d'âge** pour ses analyses.
- **Newsletter** : en France, un mineur de **moins de 15 ans** ne peut pas consentir seul. Un consentement vide vaut **non**.
- **Commentaires des conseillers** : ils servent à la relation client. Ils ne doivent contenir **ni coordonnées en double, ni données bancaires, ni données sensibles, ni jugement sur la personne**.
- **Secret** : toute clé ou « sel » utilisé par le script vit dans `.env` ou `st.secrets`, **jamais dans le dépôt**.

### Trois rappels avant de commencer

- **Une donnée pseudonymisée reste une donnée personnelle.** Si on peut retrouver la personne avec une clé ou une autre table, on n'a pas anonymisé.
- **Les données sensibles** (santé, religion, opinions politiques, appartenance syndicale…) sont en principe interdites de traitement, sauf exceptions prévues par le RGPD (article 9).
- **Deux personnes peuvent avoir le même nom.** Un doublon, c'est la même personne, pas le même nom.

---

<a id="page-3"></a>
## Page 3 · Plan d'action jour par jour

Suivez les étapes dans l'ordre. Chaque étape dit **quel fichier ouvrir**, **quelle section remplir** et **ce qu'il faut faire**. Une étape terminée = un commit.

### Lundi 14 · Intégrer et documenter

**Étape 1 (9h00 à 9h30) · Prise en main.** Lisez les pages 1 et 2. Copiez le dossier `S51_rgpd` dans votre dépôt de projet (dossier `rgpd/`). Ajoutez `.env` à votre `.gitignore` **avant** tout commit.

**Étape 2 (9h30 à 11h00) · Explorer.** Ouvrez un notebook `rgpd/exploration_crm.ipynb`. Chargez les deux CSV avec pandas. Pour chaque colonne : type, valeurs manquantes, exemples. Lisez **au moins 50 commentaires** à la main. Notez tout ce qui vous choque.
→ Remplissez [01 · section « Constats d'exploration »](modeles_rendu/01_documentation_base.md#constats).

**Étape 3 (11h00 à 12h30) · Modéliser.** Mettez à jour votre modèle MERISE (MCD puis MPD) avec trois nouvelles entités : CLIENT, UTILISATEUR (les comptes de votre application) et CONNEXION. Question à trancher : une tentative de connexion avec un identifiant qui n'existe pas, on la rattache à quoi ?
→ Remplissez [01 · section « Modèle »](modeles_rendu/01_documentation_base.md#modele).

**Étape 4 (13h30 à 15h00) · Créer et charger.** Écrivez le script SQL de création des trois tables (clés primaires, clés étrangères, contraintes), puis chargez les deux CSV. Le script doit être **rejouable** : le relancer donne le même résultat.
→ Remplissez [01 · section « Scripts »](modeles_rendu/01_documentation_base.md#scripts).

**Étape 5 (15h00 à 16h00) · Journaliser depuis l'application.** Modifiez votre application pour qu'elle écrive chaque tentative de connexion dans la table des connexions. Exemples de code en [page 4](#page-4).

**Étape 6 (16h00 à 17h00) · Dictionnaire et transformations.** Ajoutez les nouvelles tables au dictionnaire des données. Décrivez chaque transformation faite au chargement.
→ Remplissez [01 · sections « Dictionnaire » et « Transformations »](modeles_rendu/01_documentation_base.md#dictionnaire).

### Mardi 15 · Repérer les données personnelles, tenir le registre

**Étape 7 (9h00 à 11h00) · Inventaire colonne par colonne.** Pour chaque colonne des tables CLIENT, UTILISATEUR et CONNEXION : est-ce une donnée personnelle ? Directement identifiante, indirectement identifiante, sensible ? Est-elle nécessaire ? Méthode en [page 5](#page-5).
→ Remplissez [02 · section « Inventaire »](modeles_rendu/02_registre_traitements.md#inventaire).

**Étape 8 (11h00 à 12h30) · Lister les traitements.** Un traitement = un usage, avec un but. Listez tous les usages de données personnelles dans votre base **et dans votre application** (indice : il y en a au moins quatre).
→ Remplissez [02 · section « Liste des traitements »](modeles_rendu/02_registre_traitements.md#liste).

**Étape 9 (13h30 à 16h30) · Fiches du registre.** Une fiche par traitement : finalité, base légale, personnes concernées, données, destinataires, hébergement et transferts hors UE, durée de conservation, sécurité. **Chaque membre rédige au moins une fiche seul** et la signe.
→ Remplissez [02 · section « Fiches »](modeles_rendu/02_registre_traitements.md#fiches).

**Étape 10 (16h30 à 17h00) · Relecture croisée interne.** Chaque membre relit une fiche qu'il n'a pas écrite et note une question.

### Mercredi 16 · Écrire et programmer les procédures de tri

**Étape 11 (9h00 à 10h30) · Rédiger les procédures.** Pour chacune des six procédures P1 à P6 : ce qu'elle détecte, la règle appliquée, la justification, automatique ou manuelle, la fréquence. Méthode en [page 6](#page-6).
→ Remplissez [03 · sections P1 à P6](modeles_rendu/03_procedures_tri.md#procedures).

**Étape 12 (10h30 à 17h00) · Programmer.** Ouvrez `scripts/tri_rgpd.py`. Complétez les fonctions `p1_` à `p6_` **dans l'ordre**. Après chaque fonction : exécutez, vérifiez le nombre de lignes, commitez. Répartissez-vous les fonctions, mais chacun relit le code des autres.

### Jeudi 17 · Prouver, puis faire la veille

**Étape 13 (9h00 à 11h00) · Preuves.** Repartez d'une base neuve, lancez le script **deux fois** et comparez. Cherchez les faux positifs et les oublis dans les commentaires.
→ Remplissez [03 · section « Preuves »](modeles_rendu/03_procedures_tri.md#preuves).

**Étape 14 (11h00 à 12h30) · Fréquence et automatisation.** Justifiez la fréquence de chaque procédure. Bonus : planifiez le script (planificateur de tâches Windows, cron ou GitHub Actions).
→ Complétez [03 · section « Planification »](modeles_rendu/03_procedures_tri.md#planification).

**Étape 15 (13h30 à 17h00) · Veille réglementaire.** Thématique imposée : « Les règles de la PME (page 2) sont-elles conformes, et où sont hébergées nos données ? » Méthode en [page 7](#page-7).
→ Remplissez [04 · note de veille](modeles_rendu/04_note_veille.md).

### Vendredi 18 · Audit croisé et rendu

**Étape 16 (9h00 à 11h30) · Audit croisé.** Vous auditez le dépôt du groupe indiqué par le formateur, avec la grille fournie.
→ Remplissez [05 · audit croisé](modeles_rendu/05_audit_croise.md) **dans le dépôt de l'autre groupe** (ouvrez une issue GitHub avec son contenu).

**Étape 17 (11h30 à 12h30) · Corrections.** Traitez les remarques reçues. Une remarque refusée doit être justifiée dans l'issue.

**Étape 18 (13h30 à 16h00) · Restitution.** 10 minutes par groupe devant le « DPO » (le formateur) : la base avant et après, une procédure démontrée en direct, le registre. Questions individuelles.

**Étape 19 (16h00 à 17h00) · Rendu sur Simplonline** et auto-évaluation ([page 8](#page-8)).

---

<a id="page-4"></a>
## Page 4 · Lundi : intégrer et documenter

### Documenter une transformation

Une transformation, c'est **tout ce qui change une donnée entre le fichier source et la table**. Pour chacune, on écrit :

- **ce qui est fait** : « les e-mails sont passés en minuscules et sans espaces » ;
- **pourquoi** : « la même adresse est saisie en majuscules dans certaines fiches » ;
- **sur combien de lignes** : un chiffre, pas « quelques-unes » ;
- **où dans le code** : nom du script et de la fonction.

Mauvais exemple : « Nettoyage des e-mails. » Bon exemple : « `charger.py`, fonction `normaliser_email` : `strip()` puis `lower()` sur `email`, 45 fiches modifiées, pour permettre la détection des doublons. »

### Ajouter des entités au modèle MERISE

- Une entité = un objet dont on garde l'historique (un client, un compte, une connexion).
- Pour chaque association, posez-vous la question des cardinalités dans les deux sens : « un utilisateur peut-il avoir zéro connexion ? une connexion peut-elle n'avoir aucun utilisateur ? »
- Une clé étrangère **peut être vide** quand la relation est optionnelle. C'est souvent la bonne réponse pour une tentative de connexion avec un identifiant inconnu.

### Journaliser les connexions depuis l'application

**Streamlit (mot de passe dans `st.secrets`)** : ajoutez une écriture à l'endroit où vous vérifiez le mot de passe.

```python
import sqlite3
from datetime import datetime

def journaliser(identifiant, succes):
    with sqlite3.connect("donnees/projet.db") as con:
        con.execute(
            "INSERT INTO journal_connexions (id_evenement, horodatage, identifiant_saisi, resultat, navigateur) "
            "VALUES (?, ?, ?, ?, ?)",
            (f"APP{datetime.now():%Y%m%d%H%M%S%f}", datetime.now().isoformat(sep=" ", timespec="seconds"),
             identifiant, "succes" if succes else "echec", "application"),
        )
```

**Gradio** : `auth` accepte une fonction. Appelez `journaliser` dedans avant de renvoyer `True` ou `False`.

```python
def verifier(utilisateur, mot_de_passe):
    ok = mot_de_passe == os.environ["MDP_APP"]
    journaliser(utilisateur, ok)
    return ok

demo.launch(auth=verifier)
```

**Streamlit in Snowflake** : Snowflake journalise déjà les connexions (vue `SNOWFLAKE.ACCOUNT_USAGE.LOGIN_HISTORY`). Documentez cette source au lieu de coder la journalisation.

> **Limite à documenter.** Sur Streamlit Community Cloud ou Hugging Face Spaces, un fichier SQLite modifié par l'application est perdu au redéploiement. Journalisez en local et notez cette limite dans votre registre.

> **Attention au mot de passe.** On n'écrit **jamais** le mot de passe dans le journal, même en cas d'échec.

---

<a id="page-5"></a>
## Page 5 · Mardi : repérer les données personnelles, tenir le registre

### Les catégories de données

- **Directement identifiante** : désigne une personne à elle seule (nom et prénom, e-mail, téléphone).
- **Indirectement identifiante** : permet de retrouver quelqu'un en la croisant avec d'autres données (date de naissance + code postal, adresse IP, identifiant client).
- **Sensible** (article 9 du RGPD) : santé, religion, opinions politiques, appartenance syndicale, origine, orientation sexuelle, données génétiques ou biométriques.
- **Hautement personnelle sans être sensible** : données bancaires, par exemple. Elles demandent une protection renforcée.
- **Non personnelle** : ne permet pas de remonter à une personne (un montant total sur un département entier).

**Piège classique** : une colonne de texte libre peut contenir **toutes** les catégories à la fois. Elle se classe selon ce qu'elle contient réellement, pas selon son nom.

### Ce qu'est un traitement

Un traitement est un **usage** de données personnelles, avec **un but** (la finalité). La même donnée peut servir à plusieurs traitements. Exemple : l'e-mail d'un client sert à gérer ses commandes **et** à lui envoyer la newsletter. Ce sont deux traitements, avec deux bases légales différentes.

### Les rubriques d'une fiche du registre

Elles reprennent le modèle de registre de la CNIL pour les TPE et PME :

- **responsable du traitement** et contact ;
- **finalité** : à quoi ça sert, en une phrase ;
- **base légale** : contrat, consentement, intérêt légitime, obligation légale… et pourquoi celle-ci ;
- **personnes concernées** : clients, prospects, salariés ;
- **catégories de données**, en signalant les données sensibles ;
- **destinataires** : qui y accède (service, rôle, prestataire) ;
- **transferts hors de l'Union européenne** : où sont hébergés votre application et votre base ? Vérifiez, ne supposez pas ;
- **durée de conservation** et son point de départ ;
- **mesures de sécurité** : authentification, secrets, droits d'accès, journalisation.

---

<a id="page-6"></a>
## Page 6 · Mercredi : écrire et programmer les procédures de tri

### Les six procédures attendues

- **P1 · Doublons** : la même personne enregistrée plusieurs fois.
- **P2 · Minimisation** : remplacer la date de naissance par une tranche d'âge, retirer les consentements invalides.
- **P3 · Commentaires** : masquer les coordonnées et données bancaires, supprimer les données sensibles et les jugements.
- **P4 · Clients et prospects inactifs** : au-delà de la durée de conservation, plus rien d'identifiant.
- **P5 · Journal des connexions** : supprimer ce qui dépasse la durée, masquer ce qui n'aurait jamais dû y être.
- **P6 · Table d'analyse pseudonymisée** : une table pour l'application, sans nom, e-mail ni téléphone.

### Supprimer, masquer, anonymiser, pseudonymiser

- **Supprimer** : la ligne ou la valeur disparaît.
- **Masquer** : on remplace la partie problématique par un repère, par exemple `[téléphone supprimé]`. Le reste du texte est gardé.
- **Anonymiser** : on garde des données, mais **plus personne ne peut être retrouvé**, même en croisant les tables. C'est irréversible. Exemple : un total par tranche d'âge et par département, sans aucun identifiant.
- **Pseudonymiser** : on remplace l'identifiant par un code. Avec la clé, on peut retrouver la personne : **c'est toujours une donnée personnelle.**

### Pseudonymiser proprement

Un simple `hashlib.sha256(email)` ne suffit pas : n'importe qui peut hacher une liste d'e-mails et comparer. On ajoute un **secret** avec HMAC :

```python
import hmac, hashlib, os

SEL = os.environ["SEL_PSEUDO"]          # dans .env, jamais dans le dépôt

def pseudo(email):
    return hmac.new(SEL.encode(), email.encode(), hashlib.sha256).hexdigest()[:16]
```

### Détecter dans du texte libre : les expressions régulières

- Un e-mail : quelque chose, `@`, un domaine avec au moins un point.
- Un téléphone français : `0` ou `+33`, puis 9 chiffres, séparés ou non par des espaces, des points ou des tirets. **Regardez tous les formats présents dans le fichier avant d'écrire votre motif.**
- Un IBAN français : `FR`, 2 chiffres, puis des groupes de 4 caractères.
- Les données sensibles ne se détectent pas avec un motif mais avec une **liste de mots** à construire en lisant les commentaires. Elle sera imparfaite : vous mesurerez ses erreurs jeudi.

Testez vos motifs sur [regex101](https://regex101.com/) (choisissez la saveur Python) avant de les mettre dans le script.

### Un script rejouable

Le DPO relancera votre script. La deuxième exécution doit afficher **0 ligne modifiée** pour P1 à P5. Pièges fréquents :

- une colonne supprimée au premier passage fait planter le deuxième (testez si elle existe) ;
- un texte déjà masqué est re-masqué ;
- la date du jour est écrite en dur au lieu d'être passée en paramètre.

### Fréquence d'exécution

Posez-vous la question : **à quel moment la donnée devient-elle non conforme ?**

- à l'arrivée de nouvelles données → à chaque import ;
- avec le temps qui passe → selon la précision attendue (quotidien, hebdomadaire, mensuel) ;
- rarement et avec un risque d'erreur → procédure manuelle, avec une personne qui valide.

---

<a id="page-7"></a>
## Page 7 · Jeudi : prouver, puis faire la veille

### Prouver qu'une procédure fonctionne

Un comptage seul ne prouve rien. Pour chaque procédure :

1. **avant / après** : nombre de lignes concernées avant, puis après ;
2. **contrôle par échantillon** : regardez 10 lignes modifiées et 10 lignes non modifiées. Le script a-t-il eu raison ?
3. **faux positifs** : des lignes modifiées à tort (un homonyme supprimé, un commentaire anodin effacé) ;
4. **oublis** : des lignes qui auraient dû être traitées (un format de téléphone non reconnu) ;
5. **second passage** : 0 ligne modifiée.

### La veille réglementaire

**Thématique** : « Les règles de la PME sont-elles conformes, et où sont hébergées nos données ? »

**Questions à couvrir :**

- Que recommande la CNIL pour la durée de conservation des données clients et prospects ? À partir de quel événement compte-t-on ?
- Quelle durée recommande-t-elle pour les journaux de connexion ?
- L'âge de 15 ans pour le consentement : d'où vient-il ?
- Où sont physiquement hébergés votre application et votre base ? Y a-t-il un transfert hors de l'Union européenne ? Qu'est-ce que cela implique ?
- La licence de votre jeu de données ouvert autorise-t-elle votre usage ?

**Méthode attendue :**

- **au moins 4 sources**, dont la CNIL. Pour chacune : auteur, date, pourquoi elle est fiable. Une information importante doit être confirmée par une deuxième source ;
- **un outil d'agrégation** pour suivre le sujet ensuite (flux RSS de la CNIL, alerte, newsletter) et le **rythme** de veille que vous proposez ;
- **une synthèse accessible** : titres structurés, phrases courtes, liens explicites (pas de « cliquez ici ») ;
- **3 recommandations** concrètes pour le produit.

Sources pour démarrer :

- [CNIL · Les durées de conservation des données](https://www.cnil.fr/fr/les-durees-de-conservation-des-donnees)
- [CNIL · Guide des durées de conservation (PDF)](https://www.cnil.fr/sites/cnil/files/atoms/files/guide_durees_de_conservation.pdf)
- [CNIL · Référentiel gestion des activités commerciales (PDF)](https://www.cnil.fr/sites/cnil/files/atoms/files/referentiel_traitements-donnees-caractere-personnel_gestion-activites-commerciales.pdf)
- [CNIL · Recommandation sur la journalisation](https://www.cnil.fr/fr/la-cnil-publie-une-recommandation-relative-aux-mesures-de-journalisation)
- [CNIL · Modèle de registre pour les TPE et PME](https://www.cnil.fr/fr/rgpd-et-tpepme-un-nouveau-modele-de-registre-plus-simple-et-plus-didactique)

---

<a id="page-8"></a>
## Page 8 · Vendredi : audit croisé, rendu, auto-évaluation

### L'audit croisé

Vous jouez le DPO d'un autre groupe. Suivez [la grille d'audit](modeles_rendu/05_audit_croise.md). Vous **exécutez** son script, vous ne vous contentez pas de le lire. Pour vérifier qu'aucun secret n'est dans l'historique Git :

```bash
git log -p | grep -i -E "password|mot_de_passe|secret|sel_pseudo|token"
```

### Ce qui est rendu sur Simplonline

Le lien de votre dépôt GitHub, qui contient dans `rgpd/` :

- `exploration_crm.ipynb`
- le script SQL de création et le script de chargement
- le MCD et le MPD mis à jour
- `scripts/tri_rgpd.py` complété
- `01_documentation_base.md`, `02_registre_traitements.md`, `03_procedures_tri.md`, `04_note_veille.md`
- le lien vers l'issue d'audit que vous avez ouverte chez l'autre groupe (`05_audit_croise.md`)

### Auto-évaluation C9

Cochez seulement si vous pouvez le montrer.

- [ ] Mon modèle MERISE inclut CLIENT, UTILISATEUR et CONNEXION, avec des cardinalités justifiées.
- [ ] Mes scripts SQL sont dans le dépôt et se rejouent sans erreur.
- [ ] Mon dictionnaire décrit chaque colonne des nouvelles tables.
- [ ] Chaque transformation est décrite : quoi, pourquoi, combien de lignes, où dans le code.
- [ ] Mon registre couvre tous les traitements de données personnelles de la base **et** de l'application.
- [ ] Chaque procédure de tri a une règle, une justification et une fréquence.
- [ ] Mon script s'exécute deux fois de suite ; le second passage ne modifie rien.
- [ ] Je peux expliquer une procédure que je n'ai pas codée.
- [ ] Aucun secret dans le dépôt, historique compris.

### Auto-évaluation C3

- [ ] Ma thématique porte sur une réglementation que nous appliquons.
- [ ] Chaque source est datée et je sais dire pourquoi elle est fiable.
- [ ] J'ai choisi un outil d'agrégation et un rythme de veille.
- [ ] Ma synthèse est lisible par la direction et accessible.

### Ressources

- [Documentation Python · re (expressions régulières)](https://docs.python.org/fr/3/library/re.html)
- [Documentation Python · hmac](https://docs.python.org/fr/3/library/hmac.html)
- [regex101 · tester une expression régulière](https://regex101.com/)
- [pandas · traitement du texte](https://pandas.pydata.org/docs/user_guide/text.html)
- Les sources CNIL de la [page 7](#page-7)
