# Projet « Remboursement » — synthese2-R-2023-000164 (G = 164)

Prédire si une présentation du référentiel CNOPS 2014 est **non remboursée** (classe 1), puis livrer le modèle :
données versionnées (DVC), essais tracés et registre (MLflow), modèles servis, réentraînement (Prefect),
alerte (Node-RED), AutoML (FLAML, H2O), low-code (Orange) et explicabilité (SHAP, LIME, Fairlearn).

## Relancer le projet
```bash
python3.12 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
dvc pull && dvc repro                                                    # données (stockage ../stockage-dvc) + pipeline
mlflow server --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlartifacts --port 5000   # terminal dédié
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
```

## Commandes par phase
| Phase | Commande |
|---|---|
| A | `python src/explorer.py`, `python src/decouper.py` |
| B | `dvc repro`, `dvc exp run -S modele.max_depth=16`, `python src/valider.py copie.xlsx` |
| C1 | `python src/entrainer_mlflow.py --profondeur 8` (12, 16, `--algo regression_logistique`) |
| C4/C5 | `python src/entrainer_mlflow.py --version v1 --enregistrer` (puis v2), `python src/registre.py promouvoir` / `retour` |
| C6 | `mlflow models serve -m "models:/remboursement-rf@production" -p 8000 --host ::1 --env-manager local`, puis `python src/appeler_service.py requetes 8000` |
| C7 / C8 | `python src/modele_brut.py` ; `mlflow run . -P profondeur=16 --env-manager local` |
| D1–D3 | `python src/automl_flaml.py 60` (120) ; `java -jar h2o.jar &` puis `python src/automl_h2o.py` |
| D4 | `python src/enregistrer_automl.py`, service sur 8100, `python src/appeler_service.py latence` |
| D5/D6/F11 | `orange/ouvrir_orange.sh` (workflow `orange/workflow_remboursement.ows`) |
| E | `prefect server start --port 4200` ; `python flows/reentrainement.py [--profondeur 2] [--planifier]` |
| E4 | importer `nodered/flux_alerte_remboursement.json` dans Node-RED (port 1880) |
| F | `python src/expliquer.py`, `python src/journaliser_explications.py`, `python flows/reentrainement.py --fuite-decision-cnops` |

Les services écoutent sur `[::1]` (boucle locale IPv6) car le port 8000 IPv4 est occupé sur la machine de développement.
Compte rendu : `compte-rendu.pdf`.
