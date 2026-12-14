# TP 7 — Workflows MLOps

Workflow de réentraînement avec Prefect, pipeline et cache DVC, suivi MLflow et alertes Node-RED. Le détail des étapes se trouve dans [`COMMANDES.md`](COMMANDES.md).

## Configuration

- Python 3.12, puis `python3 -m venv .venv && source .venv/bin/activate`.
- Installer `pandas`, `scikit-learn`, `joblib`, `PyYAML`, `prefect`, `dvc` et les dépendances MLflow nécessaires.
- Installer Node.js et Node-RED (`npm install -g node-red`).
- Vérifier/ajuster `params.yaml`, `dvc.yaml` et les chemins de données. `data/transactions.csv` est l'entrée fournie.
- Le TP dépend aussi du modèle AutoML du TP 6 : son service est attendu sur le port 8101 et MLflow sur 5000. Configurer l'URL Prefect locale sur `http://127.0.0.1:4200/api`.

## Lancer

Depuis ce dossier, activer `.venv`, puis démarrer le serveur Prefect, le worker si un déploiement est utilisé, et Node-RED dans des terminaux séparés. Exécuter ensuite `python flow_mlops.py`. Les commandes complètes et les valeurs attendues sont dans `COMMANDES.md`.
