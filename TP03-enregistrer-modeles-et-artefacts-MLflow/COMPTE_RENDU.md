# Compte rendu — TP 3 : Enregistrer modèles et artefacts dans MLflow

Réalisé par : Alae Lahbichi (5IASDR4). Environnement partagé : `../requirements-tp01-05.txt` (MLflow 3.18.2).

## Résultats obtenus (sorties brutes dans `reports/`)

| Étape | Obtenu |
|---|---|
| 1. Trois exécutions complètes | F1 0.8549 / 0.8636 / 0.8669. Chaque exécution contient `confusion.png`, `importances.json`, le modèle et les tags `auteur`, `commit`, `jeu_de_donnees` |
| 2. Modèle packagé | `MLmodel`, `conda.yaml`, `python_env.yaml`, `requirements.txt`, `input_example.json`, `serving_input_example.json`, `model.skops`. La signature est `montant: double`, `anciennete/freq_24h/nuit: long`, sortie `long` |
| 3. Registre | v1 → F1 0.8669, v2 → 0.8636, v3 → 0.8549 |
| 4. Alias | `staging → v2`, `production → v1` (description « validee par le metier le 12/03 ») |
| 5. Retour arrière | `servi : [1]` (v2) puis `servi : [1]` (v1), sans changer une ligne du client |
| 6. Service HTTP | `{"predictions": [1]}` |
| 7. Requête invalide | HTTP 400 `SCHEMA_ENFORCEMENT_FAILED` : `Model is missing inputs ['anciennete', 'freq_24h', 'nuit']` |

Écarts avec le sujet, liés aux versions récentes :
- **Format skops** : MLflow 3.18 sérialise maintenant en `model.skops`, et non plus en `model.pkl`. Sans `skops_trusted_types=['sklearn.tree._tree.Tree']`, `log_model` échoue avec `UntrustedTypesFoundException` (je l'ai vérifié). L'option est donc ajoutée dans `train_complet.py`.
- **Chemin des artefacts** : le modèle est rangé sous `mlartifacts/<exp>/models/m-<id>/artifacts/`, et non plus dans le dossier de l'exécution.
- **Port** : le 8000 était déjà occupé sur ce poste, j'ai servi sur le port 8001.
- **Type de `montant`** : en Python, `montant` doit être un float (`8500.0`) pour respecter la signature. En HTTP, le JSON est converti automatiquement.
- **Commit hors dépôt** : le tag `commit` prend la valeur `hors-depot-git` quand le script tourne hors d'un dépôt Git, au lieu d'enregistrer un message d'erreur.

## Questions

**1. Trois éléments du dossier `model` en plus du fichier sérialisé, et leur utilité**
- `MLmodel` : la carte d'identité du modèle. Il donne les *flavors* (`python_function`, `sklearn`), c'est-à-dire comment le charger, ainsi que la **signature** (colonnes et types attendus), la version de MLflow et de scikit-learn, et le `run_id` d'origine.
- `requirements.txt`, `python_env.yaml`, `conda.yaml` : l'environnement d'exécution (versions des paquets et de Python). Ils permettent de recréer un environnement compatible pour servir le modèle ailleurs (`--env-manager virtualenv/conda`).
- `input_example.json` et `serving_input_example.json` : un exemple d'entrée réelle. Il documente le format attendu et sert à tester le service (c'est le corps d'une requête `/invocations`).

**2. Version ou alias ? Pourquoi le service utilise un alias**
Une version est un instantané **immuable** et numéroté (v1, v2, v3), relié à une exécution précise. Un alias est une **étiquette mobile** (`production`, `staging`) qui pointe vers une version et qu'on peut déplacer. Le service charge `models:/fraude@production` : promouvoir ou revenir en arrière se fait en déplaçant l'alias dans le registre, sans modifier ni redéployer le code (démontré à l'étape 5).

**3. Expliquer une décision prise il y a six mois : quelles informations ?**
- Dans le registre : la version servie à l'époque, sa description (« validée par le métier le 12/03 »), l'historique des alias et l'exécution source (`run_id`).
- Dans l'exécution : les paramètres (`n_estimators`, `max_depth`), les métriques (F1, précision, rappel, ROC AUC), les tags `commit` (le code exact), `jeu_de_donnees` (les données exactes) et `auteur`.
- Les artefacts : la matrice de confusion (quelles erreurs le modèle faisait), `importances.json` (sur quelles variables il s'appuyait), le modèle lui-même et son environnement, pour le recharger et rejouer la prédiction contestée.

**4. Pourquoi journaliser le commit Git et la version des données en tags ?**
Un modèle est le produit de **code + données + paramètres**. MLflow enregistre les paramètres, mais sans le commit on ne sait pas quel code a produit le modèle, et sans la version des données on ne peut pas le ré-entraîner à l'identique. Ces deux tags rendent l'exécution **reproductible et traçable**. On peut aussi filtrer et rechercher dessus (`tags.commit = 'a1b2c3d'`) : par exemple pour retrouver tous les modèles entraînés sur `transactions v1` le jour où l'on découvre un problème dans ces données.

**5. Intérêt de la signature pour l'équipe API du TP 10**
La signature est un **contrat d'interface** livré avec le modèle : les noms, types et caractère obligatoire de chaque colonne d'entrée, et le type de la sortie. L'équipe API peut en déduire directement son schéma de validation (par exemple un modèle Pydantic) et sa documentation, sans lire le code d'entraînement. En production, une requête mal formée est rejetée tout de suite avec un message clair (HTTP 400 « missing inputs », étape 7), au lieu d'une erreur obscure au fond de scikit-learn. Enfin, si une nouvelle version change les entrées, l'écart de signature se voit avant le déploiement.

## Livrables
- `src/train_complet.py` (et `registre.py`, `alias.py`, `retour_arriere.py`).
- Traces des appels curl réussi et invalide : `reports/etape6_curl_ok.txt`, `reports/etape7_curl_invalide.txt`.
- Captures de l'onglet Artifacts et de l'onglet Models (3 versions, 2 alias) : à prendre dans l'interface MLflow.
