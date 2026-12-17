# Fusion, nettoyage et utilisation des données

Ce document décrit le pipeline réellement présent dans le dépôt, des fichiers Silver aux tables Gold, puis de Snowflake à Streamlit. Les nombres de lignes indiqués correspondent aux CSV présents lors de la dernière vérification et peuvent varier avec une nouvelle extraction des sources.

## 1. Périmètre des données

- **Historique chargé :** 1996–2026.
- **Ères réglementaires analysées :** V10 (1997–2005), V8 (2006–2013), V6 hybride (2014–2016), Aéro large (2017–2021) et Effet de sol (2022–2025).
- **Hors de ces ères :** 1996 est classée comme ancienne ère ; 2026 est classée comme nouvelle ère (>2025). La saison 2026 reste consultable, mais n'est pas assimilée à l'ère Effet de sol.
- **Circuits :** le Gold contient les 78 circuits du référentiel ; l'application présélectionne Monza, Monaco, Spa-Francorchamps, Silverstone et Suzuka, tout en permettant de consulter tous les circuits ou une sélection personnalisée.
- **Statuts :** le fichier Gold n'est pas filtré sur les arrivées. Le filtre de l'application est dynamique.

## 2. Transformations Silver vers Gold

### Pays — `countries.csv` vers `pays.csv`

Le notebook `clean_country.ipynb` sélectionne le code ISO alpha-2 et le nom anglais, nettoie les noms, trie et dédoublonne. Il conserve `NA` comme code pays valide pour la Namibie. Le fichier contient 249 lignes dans l'export actuel.

### Circuits — `circuits.csv` vers `circuits.csv`

Le notebook `clean_circuits.ipynb` s'appuie sur les circuits, les courses et `f1db-races.csv`. Il relie les courses par `(year, round)`, attribue à chaque circuit une référence F1DB, puis convertit le pays en code ISO. La table finale compte 78 lignes et contient exactement `id_circuit`, `ref_circuit`, `nom_circuit`, `id_pays`. Elle ne contient pas les URLs d'images décrites dans d'anciennes versions de cette documentation.

### Écuries — `constructors.csv` vers `ecuries.csv`

Le notebook `clean_constructors.ipynb` normalise les références, associe les nationalités aux codes pays, applique des corrections manuelles et joint `Code_Couleur.csv`. Les couleurs absentes sont renseignées avec `#FFFFFF00`. L'export final comporte les colonnes `id_ecurie`, `ref_ecurie`, `nom_ecurie`, `id_pays`, `code_couleur` et 214 lignes. Il s'agit du référentiel constructeurs complet, pas d'une sélection filtrée par chronologie. `clean_constructors copy.ipynb` est une ancienne variante et ne décrit pas l'export actuel.

### Pilotes — `drivers.csv` vers `pilotes.csv`

Le notebook `clean_drivers.ipynb` écarte les nationalités nulles, les normalise, les associe aux pays et corrige certains cas particuliers. Le CSV actuel contient 879 pilotes et conserve la nationalité d'origine normalisée : `id_pilote`, `prenom_pilote`, `nom_pilote`, `nationality`, `id_pays`.

### Statuts — `status.csv` vers `status.csv`

Le notebook `clean_status.ipynb` renomme les colonnes, nettoie les libellés, supprime les doublons et trie par identifiant. Le référentiel comporte 141 lignes.

### Courses et tours — plusieurs sources vers `grand_prix.csv` et `resultats_laps.csv`

Le notebook `clean_lap_times.ipynb` :

1. relie les temps tour par tour à `races.csv` ;
2. fait correspondre Ergast et F1DB via `(year, round)` pour obtenir l'identifiant F1DB et la longueur du circuit ;
3. joint `results.csv` via l'identifiant de course Ergast et le pilote, afin d'ajouter le constructeur et le statut ;
4. exporte `resultats_laps.csv` au grain d'un tour par pilote et Grand Prix, ainsi que `grand_prix.csv` avec la saison, le circuit, le nom et la date.

Les fichiers actuels comptent respectivement 640 262 lignes et 589 Grands Prix. L'export ne filtre ni la période, ni les circuits, ni les statuts. Le filtre de statuts décrit dans d'anciennes cellules Markdown du notebook n'est pas appliqué dans le code d'export.

### Référentiels sans notebook

`reglementations.csv` (5 lignes) et `saisons.csv` (77 lignes, de 1950 à 2026) sont des fichiers statiques déposés directement dans Gold. L'export de `f1db-races-fastest-laps.csv` est disponible en Silver, mais il n'est consommé par aucun notebook de production identifié.

> **État des clés saison :** `id_saison` contient l'année dans `saisons.csv` comme dans `grand_prix.csv` ; la relation Grand Prix–saison est cohérente. `id_reglementation` est vide pour 2026, volontairement hors des cinq ères étudiées. Cette saison reste consultable dans l'application.

## 3. Chargement Snowflake

`sql/snowflake_init.sql` crée la base `DTOS`, le schéma `GOLD` et les tables. Il recrée les tables définies avec `CREATE OR REPLACE TABLE` ; `LOGIN_LOGS`, définie avec `CREATE TABLE IF NOT EXISTS`, conserve son historique lors d'une réexécution.

`scripts/load_snowflake.py` charge neuf exports Gold dans Snowflake. Il remplace les données déjà présentes dans les tables correspondantes, convertit les champs vides en valeurs nulles et adapte `lap_time` au type Snowflake `TIME`. Il ne charge ni `USERS` ni `LOGIN_LOGS`. Ces deux tables sont créées par `sql/snowflake_init.sql` ; le script contient un compte initial pour `USERS`, tandis que les tentatives de connexion sont ajoutées à `LOGIN_LOGS` par l'application. Les mots de passe sont stockés sous forme de hash bcrypt.

Les sorties CRM/RGPD sont produites localement par `scripts/tri_rgpd.py` dans `data/03_gold/`. Elles comprennent les clients nettoyés, les utilisateurs, le journal nettoyé, `clients_analyse` pseudonymisée et les statistiques anonymes P4.

## 4. Utilisation dans Streamlit

`app.py` lit six tables via la connexion Snowflake `DTOS.GOLD` : `CIRCUITS`, `GRAND_PRIX`, `STATUS`, `RESULTATS_LAPS`, `ECURIES` et `PILOTES`. L'authentification et l'onglet Admin lisent `USERS` ; l'authentification écrit chaque tentative dans `LOGIN_LOGS`, que l'onglet Admin consulte et filtre par statut. Ces tables applicatives ne font pas partie des neuf CSV Gold. La fonction de chargement CSV historique reste dans `app.py`, mais n'est pas utilisée. `onglets/ecuries.py` peut lire `data/03_gold/pilotes.csv` localement si le DataFrame des pilotes reçu par l'onglet est vide.

| Fichier Gold | Usage dans l'application |
| :--- | :--- |
| `circuits.csv` | Chargé depuis Snowflake ; sélection des circuits, libellés et pages Circuits/Graphiques |
| `grand_prix.csv` | Chargé depuis Snowflake ; sélection des saisons et enrichissement des tours avec année, circuit, nom et date |
| `status.csv` | Chargé depuis Snowflake ; détermine les statuts retenus lorsque le filtre est activé |
| `resultats_laps.csv` | Chargé depuis Snowflake ; source des métriques, graphiques et analyses par circuit/écurie |
| `ecuries.csv` | Chargé depuis Snowflake ; enrichit les statistiques et les fiches écuries |
| `pilotes.csv` | Chargé depuis Snowflake ; noms de pilotes, avec repli local possible dans l'onglet Écuries |
| `pays.csv` | Chargé par le script Snowflake, mais pas lu par les onglets Streamlit |
| `reglementations.csv` | Chargé par le script Snowflake ; les plages/labels d'ères utilisés dans l'interface et les graphiques sont codés dans le code Python |
| `saisons.csv` | Chargé par le script Snowflake, mais pas lu par les onglets Streamlit |

### Filtres et calculs visibles

- La période initiale de l'interface est « Toute l'ère moderne (1997–2026) ». Une option permet de consulter tout l'historique, et le curseur de saison peut atteindre les années disponibles, dont 1996 et 2026.
- Les cinq ères utilisées pour comparer les réglementations s'arrêtent en 2025. Les saisons hors des plages, dont 2026, sont catégorisées séparément comme nouvelle ère dans les graphiques par réglementation.
- Le filtre de courses/tours validés est activé par défaut. L'application cherche les statuts `Finished` et `+N Lap(s)` ; si aucun libellé ne correspond, elle utilise les identifiants 1 et 11–19.
- L'exclusion des deux premiers tours et du dernier tour est activée par défaut mais peut être désactivée.
- La vitesse moyenne au tour est calculée dans l'onglet Graphiques : `lap_length` en kilomètres divisé par `lap_time` en secondes, puis multiplié par 3 600 pour obtenir des km/h. Les chronos sont aussi comparés en meilleur, médian ou moyen.
