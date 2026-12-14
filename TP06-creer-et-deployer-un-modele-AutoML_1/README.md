# TP 6 — AutoML

Comparaison d'AutoML avec FLAML et H2O sur les transactions de `data/transactions.csv`, suivi des essais via MLflow et promotion/serving des modèles.

## Configuration

- Python 3.10 ou 3.11 recommandé pour la compatibilité de H2O.
- Créer un environnement local : `python3 -m venv .venv && source .venv/bin/activate` (Windows : `.venv\\Scripts\\Activate.ps1`).
- Installer `pandas`, `scikit-learn`, `mlflow`, `flaml[automl]`, `h2o`, `joblib` et `requests`.
- Pour H2O, installer Java (JDK) et vérifier `java -version`.
- Les scripts s'attendent à être lancés depuis la racine de ce dossier. Les modèles et résultats sont écrits sous `models/`, `reports/` et dans la base MLflow locale.

## Démarrage

Lancer les scripts selon le sujet : `python src/flaml_automl.py` ou `python src/h2o_automl.py`. Le service MLflow peut être lancé dans un autre terminal avec `mlflow server --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000`. Vérifier les ports indiqués dans les scripts avant de démarrer plusieurs serveurs.
