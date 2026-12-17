# Documentation des scripts et du pipeline

Ce document décrit les notebooks et le chargeur présents dans `scripts/`, en fonction de leur traitement et de leurs exports actuels.

## Préparation des référentiels

### `clean_country.ipynb`

- **Entrée :** `data/02_silver/countries.csv`.
- **Sortie :** `data/03_gold/pays.csv`.
- Sélectionne le code ISO alpha-2 et le nom anglais, nettoie les noms, conserve le code `NA` qui est une valeur ISO valide (Namibie), trie et dédoublonne.

### `clean_circuits.ipynb`

- **Entrées :** `circuits.csv`, `races.csv`, `f1db-races.csv` dans Silver et `data/03_gold/pays.csv`.
- **Sortie :** `data/03_gold/circuits.csv` (78 lignes dans l'export actuel).
- Relie les identifiants de courses des deux sources via `(year, round)`, puis détermine une référence de circuit F1DB pour chaque circuit Ergast.
- Convertit les noms de pays en codes ISO alpha-2, avec des alias manuels pour les noms non concordants.
- Le CSV final contient uniquement `id_circuit`, `ref_circuit`, `nom_circuit`, `id_pays`. Il ne contient pas d'URL de tracé ou de drapeau.

### `clean_constructors.ipynb`

- **Entrées :** `constructors.csv`, `countries.csv` et `Code_Couleur.csv` dans Silver.
- **Sortie :** `data/03_gold/ecuries.csv` (214 lignes dans l'export actuel).
- Normalise `constructorRef`, associe la nationalité au code pays avec des corrections manuelles, puis joint les couleurs d'écuries.
- Remplace les couleurs absentes par `#FFFFFF00`.
- Le CSV final contient `id_ecurie`, `ref_ecurie`, `nom_ecurie`, `id_pays`, `code_couleur`. Il s'agit du référentiel constructeurs ; le notebook actuel ne le filtre pas sur une période d'activité.
- `clean_constructors copy.ipynb` est une variante distincte et ancienne fondée sur la chronologie F1DB ; ce n'est pas le notebook utilisé pour l'export Gold courant.

### `clean_drivers.ipynb`

- **Entrées :** `drivers.csv` et `countries.csv` dans Silver.
- **Sortie :** `data/03_gold/pilotes.csv` (879 lignes dans l'export actuel).
- Retient les pilotes ayant une nationalité, normalise la nationalité, l'associe à un code pays et corrige certains cas particuliers.
- Le CSV final conserve `nationality` en plus de `id_pilote`, `prenom_pilote`, `nom_pilote` et `id_pays`.

### `clean_status.ipynb`

- **Entrée :** `data/02_silver/status.csv`.
- **Sortie :** `data/03_gold/status.csv` (141 lignes dans l'export actuel).
- Renomme l'identifiant et le libellé, nettoie les libellés, supprime les doublons et trie par identifiant.

## Données de courses et de tours

### `clean_lap_times.ipynb`

- **Entrées :** `lap_times.csv`, `races.csv`, `f1db-races.csv` et `results.csv` dans Silver.
- **Sorties :** `data/03_gold/resultats_laps.csv` (640 262 lignes) et `data/03_gold/grand_prix.csv` (589 lignes dans les exports actuels).
- Associe les tours aux éditions des courses, d'abord via les identifiants Ergast, puis via `(year, round)` pour récupérer les identifiants historiques F1DB et la longueur de circuit.
- Joint les résultats d'une course pour récupérer l'écurie et le statut du pilote.
- Exporte une ligne par tour avec `id_grand_prix`, `id_pilote`, `id_lap`, `id_ecurie`, `id_statu`, `lap_time` et `lap_length`. `grand_prix.csv` regroupe l'année, le circuit, le nom et la date du Grand Prix.
- L'export est historique : il commence en 1996 et ne filtre pas les statuts, les circuits ni les années. Certaines cellules Markdown du notebook mentionnent un filtrage 1997–2026 et des statuts terminés, mais ces filtres ne sont pas exécutés à l'export.
- Dans Streamlit, les filtres sont appliqués à la volée. L'option « Courses / tours validés uniquement » reconnaît les libellés `Finished` et `+N Lap(s)` ; en l'absence de correspondances, l'application retombe sur les codes 1 et 11–19.

## Chargement Snowflake

### `load_snowflake.py`

- Lit les accès à Snowflake depuis `.streamlit/secrets.toml`. Si ce fichier est absent, tente de lire les variables `SNOWFLAKE_*` dans `.streamlit/.env` et génère le fichier secrets.
- Charge les neuf CSV Gold F1 dans les tables correspondantes : `PAYS`, `REGLEMENTATIONS`, `STATUS`, `CIRCUITS`, `PILOTES`, `ECURIES`, `SAISONS`, `GRAND_PRIX` et `RESULTATS_LAPS`.
- Charge aussi `CLIENTS_ANALYSE` et `STATISTIQUES_ANONYMES` si leurs CSV RGPD sont présents dans `data/03_gold`.
- Remplace les données déjà présentes dans chaque table cible lors du chargement. Ne charge ni `USERS`, ni `LOGIN_LOGS`, ni les tables CRM/RGPD : elles sont créées ou alimentées séparément par les procédures RGPD.
- Convertit les valeurs vides en valeurs nulles et ajoute le préfixe horaire requis aux temps au tour avant leur écriture dans Snowflake.

## Référentiels Gold statiques et autres fichiers

- `reglementations.csv` et `saisons.csv` sont des référentiels statiques, sans notebook de génération dans le dépôt. `saisons.csv` contient 77 années, de 1950 à 2026.
- Les clés `id_saison` de `saisons.csv` et `grand_prix.csv` correspondent aux années ; la relation entre les deux tables est cohérente. La ligne 2026 de `saisons.csv` a un `id_reglementation` vide, car cette année reste consultable hors des cinq ères étudiées (1997–2025).
- `f1db-races-fastest-laps.csv` est présent dans Silver mais n'est utilisé par aucun des notebooks actifs ci-dessus.

Pour la liste précise des colonnes et des types SQL, voir `dictionnaire_csv_gold.md` et `dictionnaire_tables.md`.
