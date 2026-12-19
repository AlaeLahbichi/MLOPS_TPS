# TP 3 — Enregistrer modèles et artefacts dans MLflow

Exécution journalisée en entier (paramètres, métriques, tags, artefacts), modèle packagé avec signature, trois versions dans le registre, alias `staging` et `production`, retour arrière, service HTTP.

## Environnement (partagé TP 1 à 5)

```bash
source ../.venv/bin/activate        # .venv cree a la racine avec ../requirements-tp01-05.txt
```

## Lancer

```bash
# terminal 1
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
# terminal 2
for p in '200 8' '300 12' '500 16'; do python src/train_complet.py $p; done   # sous bash
python src/registre.py         # 3 versions du modele 'fraude'
python src/alias.py            # staging -> v2, production -> v1
python src/retour_arriere.py   # v2 en production puis retour a v1
# terminal 3 : le port 8000 etait pris sur ce poste, d'ou 8001
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
mlflow models serve -m 'models:/fraude@production' -p 8001 --env-manager local
# terminal 2
curl -X POST http://127.0.0.1:8001/invocations -H 'Content-Type: application/json' \
  -d '{"dataframe_records": [{"montant": 8500, "anciennete": 3, "freq_24h": 9, "nuit": 1}]}'
```

Les sorties obtenues sont dans `reports/`. Les réponses aux questions sont dans [COMPTE_RENDU.md](COMPTE_RENDU.md).
