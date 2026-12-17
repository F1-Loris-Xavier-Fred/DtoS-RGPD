# Dictionnaire des fichiers Gold

Schéma des fichiers réellement présents dans `data/03_gold/`. Les types SQL sont ceux déclarés dans `sql/snowflake_init.sql`; ils ne signifient pas nécessairement que chaque CSV est validé par ces contraintes avant chargement.

Les exports reflètent l'historique fourni par les sources. `grand_prix.csv` couvre 1996–2026 et `resultats_laps.csv` contient les statuts disponibles, sans filtre de période, de circuit ou de statut. Ces filtres sont appliqués dans `app.py`.

## `pays.csv`

- **Produit par :** `scripts/clean_country.ipynb`
- **Sources :** `data/02_silver/countries.csv`
- **Colonnes :**

| Colonne | Type SQL | Description |
| :--- | :--- | :--- |
| `id_pays` | `VARCHAR(2)` | Code pays ISO alpha-2, clé primaire |
| `nom_pays` | `VARCHAR(255)` | Nom anglais du pays |

## `circuits.csv`

- **Produit par :** `scripts/clean_circuits.ipynb`
- **Sources :** `circuits.csv`, `races.csv`, `f1db-races.csv` dans Silver et `data/03_gold/pays.csv`
- **Périmètre :** référentiel complet des 78 circuits, pas seulement les cinq circuits mis en avant.
- **Colonnes :**

| Colonne | Type SQL | Description |
| :--- | :--- | :--- |
| `id_circuit` | `INT` | Identifiant du circuit, clé primaire |
| `ref_circuit` | `VARCHAR(255)` | Référence/slug F1DB, unique |
| `nom_circuit` | `VARCHAR(255)` | Nom du circuit |
| `id_pays` | `VARCHAR(2)` | Code pays ISO alpha-2, clé étrangère vers `pays.id_pays` |

Le fichier final ne contient pas de nom officiel distinct, d'URL de tracé ou d'URL de drapeau.

## `ecuries.csv`

- **Produit par :** `scripts/clean_constructors.ipynb`
- **Sources :** `constructors.csv`, `countries.csv` et `Code_Couleur.csv` dans Silver.
- **Périmètre :** référentiel des 214 constructeurs, sans filtre de chronologie.
- **Colonnes :**

| Colonne | Type SQL | Description |
| :--- | :--- | :--- |
| `id_ecurie` | `INT` | Identifiant constructeur, clé primaire |
| `ref_ecurie` | `VARCHAR(255)` | Référence normalisée du constructeur, unique |
| `nom_ecurie` | `VARCHAR(255)` | Nom du constructeur |
| `id_pays` | `VARCHAR(2)` | Code pays ISO alpha-2, clé étrangère vers `pays.id_pays` |
| `code_couleur` | `VARCHAR(9)` | Couleur hexadécimale ; les couleurs absentes sont remplacées par `#FFFFFF00` |

## `pilotes.csv`

- **Produit par :** `scripts/clean_drivers.ipynb`
- **Sources :** `drivers.csv` et `countries.csv` dans Silver.
- **Périmètre :** référentiel de 879 pilotes après exclusion des nationalités nulles.
- **Colonnes :**

| Colonne | Type SQL | Description |
| :--- | :--- | :--- |
| `id_pilote` | `INT` | Identifiant pilote, clé primaire |
| `prenom_pilote` | `VARCHAR(255)` | Prénom |
| `nom_pilote` | `VARCHAR(255)` | Nom de famille |
| `nationality` | `VARCHAR(255)` | Nationalité source normalisée |
| `id_pays` | `VARCHAR(2)` | Code pays ISO alpha-2, clé étrangère vers `pays.id_pays` |

## `reglementations.csv`

- **Source :** référentiel statique Gold, sans notebook de nettoyage dédié.
- **Périmètre :** cinq ères réglementaires de 1997 à 2025. L'année 2026 n'est pas intégrée à l'ère Effet de sol.
- **Colonnes :**

| Colonne | Type SQL | Description |
| :--- | :--- | :--- |
| `id_reglementation` | `INT` | Identifiant de l'ère, clé primaire |
| `nom_ere` | `VARCHAR(255)` | Nom de l'ère |
| `caracteristiques` | `VARCHAR(255)` | Description synthétique |
| `annee_deb_regle` | `INT` | Première année de l'ère |
| `annee_fin_regle` | `INT` | Dernière année de l'ère |

## `saisons.csv`

- **Source :** référentiel statique Gold.
- **Colonnes :**

| Colonne | Type SQL | Description |
| :--- | :--- | :--- |
| `id_saison` | `INT` | Année de la saison, clé primaire (1950–2026, 77 lignes) ; correspond à `grand_prix.id_saison` |
| `id_reglementation` | `INT` | Identifiant d'ère, nullable, clé étrangère vers `reglementations.id_reglementation` ; 48 valeurs sont vides, dont 2026, hors des cinq ères étudiées |

Le lien `grand_prix.id_saison` → `saisons.id_saison` est cohérent : les deux colonnes portent l'année. L'absence de réglementation pour 2026 est intentionnelle ; cette saison reste consultable hors des cinq ères étudiées.

## `grand_prix.csv`

- **Produit par :** `scripts/clean_lap_times.ipynb`
- **Sources :** `lap_times.csv`, `races.csv` et `f1db-races.csv` dans Silver.
- **Périmètre :** 589 éditions de Grands Prix présentes dans les tours, couvrant 1996–2026.
- **Colonnes :**

| Colonne | Type SQL | Description |
| :--- | :--- | :--- |
| `id_grand_prix` | `INT` | Identifiant F1DB du Grand Prix, clé primaire |
| `id_saison` | `INT` | Année civile de la saison (1996–2026 dans l'export actuel) |
| `id_circuit` | `INT` | Identifiant du circuit, clé étrangère vers `circuits.id_circuit` |
| `nom_grand_prix` | `VARCHAR(255)` | Nom du Grand Prix |
| `date_grand_prix` | `DATE` | Date du Grand Prix |

## `status.csv`

- **Produit par :** `scripts/clean_status.ipynb`
- **Source :** `status.csv` dans Silver.
- **Colonnes :**

| Colonne | Type SQL | Description |
| :--- | :--- | :--- |
| `id_statu` | `INT` | Identifiant de statut, clé primaire |
| `libelle_statu` | `VARCHAR(255)` | Libellé du statut |

## `resultats_laps.csv`

- **Produit par :** `scripts/clean_lap_times.ipynb`
- **Sources :** `lap_times.csv`, `races.csv`, `f1db-races.csv` et `results.csv` dans Silver.
- **Grain :** une ligne par Grand Prix, pilote et tour. L'export actuel contient 640 262 lignes.
- **Colonnes :**

| Colonne | Type SQL | Description |
| :--- | :--- | :--- |
| `id_grand_prix` | `INT` | Identifiant F1DB du Grand Prix, partie 1 de la clé primaire composite et clé étrangère vers `grand_prix.id_grand_prix` |
| `id_pilote` | `INT` | Identifiant pilote, partie 2 de la clé primaire composite et clé étrangère vers `pilotes.id_pilote` |
| `id_lap` | `INT` | Numéro du tour, partie 3 de la clé primaire composite |
| `id_ecurie` | `INT` | Identifiant constructeur, clé étrangère vers `ecuries.id_ecurie` |
| `id_statu` | `INT` | Statut du pilote pour le Grand Prix, clé étrangère vers `status.id_statu` |
| `lap_time` | `TIME` | Temps au tour ; le CSV contient le temps en minutes/secondes et le chargeur le convertit au format accepté par Snowflake |
| `lap_length` | `FLOAT` | Longueur du circuit en kilomètres, issue de F1DB |

La clé primaire composite déclarée est `(id_grand_prix, id_pilote, id_lap)`. Des temps ou longueurs manquants peuvent être ignorés dans les calculs concernés.

## Tables applicatives (sans CSV Gold)

Il n'existe pas de `login_logs.csv` dans Gold. `LOGIN_LOGS` est créée par `sql/snowflake_init.sql` et alimentée par l'application. `USERS` existe aussi dans Snowflake ; `scripts/tri_rgpd.py` peut produire `utilisateurs.csv` pour conserver la relation locale CRM/utilisateur. Ce fichier ne contient pas de mot de passe utilisable : il ne doit pas écraser les comptes applicatifs de Snowflake sans génération des hashes bcrypt.

## Exports CRM/RGPD locaux

`scripts/tri_rgpd.py` peut produire les exports suivants dans `data/03_gold/` :

| Fichier | Contenu |
| :--- | :--- |
| `crm_clients_nettoye.csv` | Fiches CRM après P1 à P4 |
| `utilisateurs.csv` | Comptes locaux dérivés des e-mails CRM |
| `journal_connexions_nettoye.csv` | Journal après P5 |
| `clients_analyse.csv` | Table pseudonymisée P6 |
| `statistiques_anonymes.csv` | Agrégats anonymes P4 |

Ces exports ne remplacent pas les fichiers Gold F1. Ils doivent être chargés dans des tables distinctes ou transférés au groupe selon le schéma Snowflake retenu.
