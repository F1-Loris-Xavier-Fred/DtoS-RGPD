# 🏎️ Data to Survive

Analyse des performances en Formule 1 sur l'historique disponible (**1996–2026**), avec un focus sur cinq circuits emblématiques (**Monza, Monaco, Spa-Francorchamps, Silverstone et Suzuka**) et sur l'**Axe 1 : Vitesse pure & Chronos en course**.

Les ères réglementaires étudiées couvrent **1997–2025**. Les saisons **1996** et **2026** restent consultables dans les données et les graphiques, mais sont classées respectivement comme ancienne ère et nouvelle ère, en dehors des cinq ères réglementaires étudiées.

**Équipe :** Loris, Xavier et Fred

---

## 🎯 Objectifs du projet (Focus Courses — Axe 1)

* Mesurer l'évolution des temps au tour et des vitesses par circuit, saison et ère réglementaire.
* Comparer les temps au tour et les vitesses moyennes calculées à partir de la longueur du circuit et du temps au tour.
* Filtrer dynamiquement les tours selon le statut de course et, par défaut, exclure les deux premiers tours ainsi que le dernier tour.
* Restituer les analyses via une base relationnelle **Snowflake** et une application interactive **Streamlit**.

L'application propose par défaut les cinq circuits du projet, mais permet aussi de sélectionner tous les circuits ou un sous-ensemble personnalisé.

---

## 📋 Suivi du projet & Organisation

* **Google Sheets**
  * Suivi quotidien des tâches -> [Tableau de suivi — Data to Survive](https://docs.google.com/spreadsheets/d/1i7hicBHCIE0ChhZ_ZcqStX2iAYfbgVwJfkxkMjlQ4_U/edit?gid=0#gid=0)
* **Github**
  * **Organisation** -> [F1-Loris-Xavier-Fred](https://github.com/F1-Loris-Xavier-Fred)
  * **Repository** -> [Data-to-Survive](https://github.com/F1-Loris-Xavier-Fred/DtoS-RGPD)
  * **Kanban** -> [Kanban Projet Data to Survive](https://github.com/orgs/F1-Loris-Xavier-Fred/projects/4)
* **Branches Git**
  * **`main`** branche version stable du projet [-> lien](https://github.com/F1-Loris-Xavier-Fred/DtoS-RGPD/tree/main)
  * **`dev`** branche d'intégration commune de l'équipe [-> lien](https://github.com/F1-Loris-Xavier-Fred/DtoS-RGPD/tree/dev) 
  * **`dev-fred`** branche de développement de **Fred** [-> lien](https://github.com/F1-Loris-Xavier-Fred/DtoS-RGPD/tree/dev-fred)
  * **`dev-xavier`** branche de développement de **Xavier** [-> lien](https://github.com/F1-Loris-Xavier-Fred/DtoS-RGPD/tree/dev-xav)
  * **`dev-loris`** branche de développement de **Loris** [-> lien](https://github.com/F1-Loris-Xavier-Fred/DtoS-RGPD/tree/dev-loris)

---

## 📦 Source des données

### Datasets utilisés

* **TracingInsights RaceData :** <https://github.com/TracingInsights/RaceData> (licence CC0-1.0), archive `data/01_bronze/TracingInsights.zip`.
* **F1DB :** <https://github.com/f1db/f1db> (licence CC-BY-4.0), archive `data/01_bronze/f1db.zip`.
* **Country List :** <https://github.com/Imagin-io/country-nationality-list> (référentiel de pays et nationalités), archive `data/01_bronze/country_list.zip`.

Les archives sont extraites et préparées dans `data/02_silver/`. Les notebooks utilisent les fichiers Silver présents dans le dépôt ; tous les fichiers sources ne sont pas consommés par l'application.

### Principaux fichiers Silver utilisés

* **TracingInsights RaceData :** `circuits.csv`, `races.csv`, `drivers.csv`, `constructors.csv`, `status.csv`, `results.csv` et `lap_times.csv`.
* **F1DB :** `f1db-races.csv`, utilisé pour faire correspondre les courses et récupérer la longueur du tracé (`courseLength`).
* **Country List :** `countries.csv`, utilisé pour associer les nationalités à un code pays.
* **Couleurs d'écuries :** `Code_Couleur.csv`, utilisé pour renseigner `code_couleur`.

`f1db-races-fastest-laps.csv` est présent dans Silver mais n'est pas consommé par les notebooks de production actuels.

---

## 🗄️ Architecture de la base de données (`DTOS.GOLD`)

| Nom | Description |
| :--- | :--- |
| **`pays`** | Référentiel pays (`id_pays`, `nom_pays`) |
| **`circuits`** | Référentiel des circuits (`id_circuit`, `ref_circuit`, `nom_circuit`, `id_pays`) |
| **`ecuries`** | Référentiel des constructeurs (`id_ecurie`, `ref_ecurie`, `nom_ecurie`, `id_pays`, `code_couleur`) |
| **`pilotes`** | Référentiel des pilotes (`id_pilote`, `prenom_pilote`, `nom_pilote`, `nationality`, `id_pays`) |
| **`reglementations`** | Ères réglementaires (`id_reglementation`, `nom_ere`, `caracteristiques`, `annee_deb_regle`, `annee_fin_regle`) |
| **`saisons`** | Années de saison et rattachement optionnel à une réglementation (`id_saison`, `id_reglementation`) |
| **`grand_prix`** | Éditions de Grands Prix présentes dans l'historique (`id_grand_prix`, `id_saison`, `id_circuit`, `nom_grand_prix`, `date_grand_prix`) |
| **`status`** | Status de fin de course (`id_statu`, `libelle_statu`) |
| **`resultats_laps`** | Table de faits tour par tour (`id_grand_prix`, `id_pilote`, `id_lap`, `id_ecurie`, `id_statu`, `lap_time`, `lap_length`) |
| **`users`** | Comptes et rôles de connexion ; table Snowflake sans CSV Gold, avec un compte initial défini dans le SQL |
| **`login_logs`** | Journal des tentatives de connexion (date, identifiant, statut, motif) ; table Snowflake sans CSV Gold |
| **`villes`**, **`rues`**, **`adresses`** | Structure postale des clients |
| **`clients`** | Données CRM privées et temporaires avant les procédures RGPD |
| **`clients_analyse`** | Table pseudonymisée P6, sans lien direct vers `clients` |
| **`statistiques_anonymes`** | Agrégats P4 sans identifiant individuel |

> **Cohérence des saisons :** les `id_saison` de `saisons.csv` correspondent aux années (1950–2026), comme dans `grand_prix.csv`. La saison 2026 n'est rattachée à aucune réglementation : elle reste consultable, mais hors des cinq ères étudiées (1997–2025).

---

## 🛠️ Stack technique & Pipeline (Architecture Médaillon)

1. **Bronze (`data/01_bronze/`) :** stockage brut des archives `.zip` et des CSV sources non modifiés.
2. **Silver (`data/02_silver/`) :** fichiers extraits et préparés pour les transformations.
3. **Gold (`data/03_gold/`) :** référentiels et tables de faits produits par les notebooks `scripts/clean_*.ipynb`.
4. **Stockage & Modélisation (Snowflake) :** création des tables avec `sql/snowflake_init.sql`, puis chargement par `scripts/load_snowflake.py`.
5. **Visualisation (Streamlit) :** application interactive modulaire (`app.py`, `onglets/`).

---

### Dictionnaire Gold & Alimentation de `data/03_gold/`

Les documents `docs/dictionnaire_csv_gold.md`, `docs/dictionnaire_tables.md`, `docs/readme_script.md` et `docs/fusion&nettoyage.md` détaillent les CSV Gold, les relations, les transformations et l'utilisation par l'application :

* `clean_country.ipynb` -> `pays.csv`
* `clean_circuits.ipynb` -> `circuits.csv`
* `clean_constructors.ipynb` -> `ecuries.csv`
* `clean_drivers.ipynb` -> `pilotes.csv`
* `clean_status.ipynb` -> `status.csv`
* `clean_lap_times.ipynb` -> `resultats_laps.csv` et `grand_prix.csv`

Le notebook exporte l'historique des tours sans filtrer les statuts ni les années. Les filtres d'analyse sont appliqués dans `app.py`.

---

## 📁 Structure du dépôt

```text
Data-to-Survive/
├── .streamlit/
│   └── config.toml               # Configuration du thème Streamlit
├── assets/                       # Logos et feuille de style CSS
├── data/
│   ├── 01_bronze/                # Archives brutes (.zip) et CSV sources non modifiés
│   ├── 02_silver/                # CSV extraits et audités
│   └── 03_gold/                  # Fichiers CSV finaux nettoyés prêts pour Snowflake
├── docs/
│   ├── cahier_des_charges.md
│   ├── dictionnaire_csv_gold.md
│   ├── dictionnaire_tables.md    # Dictionnaire des tables Snowflake et relations
│   ├── fusion&nettoyage.md       # Transformations et usage des données
│   └── readme_script.md          # Documentation des notebooks de nettoyage
├── onglets/
│   ├── __init__.py
│   ├── auth.py                  # Connexion et déconnexion des utilisateurs
│   ├── accueil.py                # Vue d'ensemble et KPIs globaux
│   ├── entonnoir.py              # Filtrage progressif et entonnoir de données
│   ├── graph.py                  # Visualisations chronos et vitesses par ère
│   ├── circuits.py               # Analyse des circuits sélectionnés
│   ├── ecuries.py                # Analyse par écurie
│   └── admin.py                  # Consultation utilisateurs et logs (admins uniquement)
├── scripts/
│   ├── clean_country.ipynb       # Nettoyage du référentiel pays
│   ├── clean_circuits.ipynb      # Nettoyage du référentiel des circuits
│   ├── clean_constructors.ipynb  # Nettoyage des écuries et codes pays
│   ├── clean_drivers.ipynb       # Nettoyage des pilotes et codes pays
│   ├── clean_lap_times.ipynb     # Nettoyage des tours, longueurs, statuts et GP
│   ├── clean_status.ipynb        # Nettoyage des libellés de statuts
│   └── load_snowflake.py         # Chargement des tables Gold dans Snowflake
├── sql/
│   └── snowflake_init.sql        # Création de la base, du schéma et des tables
├── .gitignore
├── app.py                        # Point d'entrée de l'application Streamlit
├── README.md
└── requirements.txt              # Dépendances Python
```

---

## 🚀 Lancement de l'application

### 1. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 2. Initialiser Snowflake et configurer les accès

Exécuter `sql/snowflake_init.sql` dans Snowflake pour créer `DTOS.GOLD`, dont la table `LOGIN_LOGS`. **Attention :** le script recrée les tables déclarées avec `CREATE OR REPLACE TABLE` ; ne pas le relancer sur une base contenant des données à conserver. `LOGIN_LOGS` est créée avec `CREATE TABLE IF NOT EXISTS`, donc son historique n'est pas recréé par ce script.

Créer `.streamlit/secrets.toml` (ne jamais le committer) avec les identifiants du compte Snowflake :

```toml
[connections.snowflake]
account = "..."
user = "..."
password = "..."
role = "..."
warehouse = "DTOS_WH"
database = "DTOS"
schema = "GOLD"
```

Le chargeur accepte également un fichier `.streamlit/.env` avec les variables `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, `SNOWFLAKE_ROLE`, `SNOWFLAKE_WAREHOUSE`, `SNOWFLAKE_DATABASE` et `SNOWFLAKE_SCHEMA` ; il génère alors `.streamlit/secrets.toml`.

### 3. Charger les tables Gold

Après création des tables et configuration des accès :

```bash
python scripts/load_snowflake.py
```

Le chargeur remplace le contenu des tables F1 correspondant aux CSV Gold. Il charge aussi `CLIENTS_ANALYSE` et `STATISTIQUES_ANONYMES` si leurs exports locaux sont présents. `USERS`, `LOGIN_LOGS` et les autres tables CRM sont créés ou alimentés séparément.

### 3bis. Exécuter les procédures RGPD localement

```powershell
$env:SEL_PSEUDO="secret-local-ne-pas-versionner"
python scripts/tri_rgpd.py --base donnees/projet.db --date 2026-12-14
```

Le script crée la base locale si nécessaire, applique P1 à P6 et produit dans `data/03_gold/` :

- `crm_clients_nettoye.csv`
- `journal_connexions_nettoye.csv`
- `clients_analyse.csv`
- `statistiques_anonymes.csv`

Ces CSV sont les exports à transférer vers Snowflake ou GitHub, selon la destination prévue.

### 4. Créer les comptes applicatifs et lancer Streamlit

La connexion de l'application vérifie les comptes dans `DTOS.GOLD.USERS`. Le script SQL d'initialisation contient un compte initial ; vérifie et adapte cette entrée avant son exécution. Les autres comptes sont ajoutés séparément dans Snowflake. Les mots de passe doivent être stockés sous forme de hash bcrypt, jamais en clair. Pour générer un hash localement sans inscrire le mot de passe dans le dépôt :

```bash
python -c "import bcrypt; print(bcrypt.hashpw(input('Mot de passe: ').encode(), bcrypt.gensalt()).decode())"
```

Pour tout compte supplémentaire, insérer le nom d'utilisateur, ce hash et le rôle voulu dans `DTOS.GOLD.USERS` depuis Snowflake.

```bash
streamlit run app.py
```

L'application comprend les onglets **Accueil**, **Entonnoir**, **Graphiques**, **Circuits** et **Écuries**. L'onglet **Admin**, visible uniquement pour les comptes ayant le rôle `admin`, permet de consulter et rechercher les utilisateurs et de consulter les tentatives de connexion, filtrées par statut (`SUCCESS` ou `FAILED`). Les événements sont stockés dans `DTOS.GOLD.LOGIN_LOGS`.
