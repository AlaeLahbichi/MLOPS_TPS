# TP 6 — Expériences AutoML

Scripts d'inspection, de génération de données et d'entraînement AutoML dans `src/`.

## Configuration

- Python 3.10 ou 3.11 recommandé.
- À la racine du dossier : `python3 -m venv .venv && source .venv/bin/activate`.
- Installer `pandas`, `scikit-learn`, `flaml[automl]`, `mlflow` et `joblib`.
- Les scripts utilisent `data/transactions.csv` et déposent les modèles/rapports dans `models/` et `reports/`.

Exécuter `python src/inspection.py`, `python src/automl.py` ou `python src/reference.py` selon la partie voulue. MLflow local peut être démarré avec `mlflow server --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000`.
