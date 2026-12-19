# TP 2 — Mettre en œuvre un pipeline MLOps simple

Pipeline en trois étapes (préparer, entraîner, évaluer) piloté par `params.yaml`, journalisé dans MLflow (une exécution parente et des exécutions enfants), avec une règle de validation avant enregistrement, et rendu portable par `MLproject`. Les quatre défis bonus sont faits.

## Environnement (partagé TP 1 à 5)

```bash
source ../.venv/bin/activate        # .venv cree a la racine avec ../requirements-tp01-05.txt
```

## Lancer

```bash
# terminal 1 (depuis ce dossier)
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts

# terminal 2
python pipeline.py                                                         # valider -> preparer -> entrainer -> evaluer -> registre
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
mlflow run . --env-manager local --experiment-name tp2-pipeline            # version portable

# defis
python src/mesurer.py                       # defi 1 : taille + latence
python pipeline_defi.py binome-alae         # defi 1 (modele choisi par entrainement.modele dans params.yaml)
python src/seuil_cout.py                    # defi 2
python src/valider.py data/transactions_corrompu.csv   # defi 3
```

`data/transactions.csv` est le jeu du TP 1 (5 000 lignes, md5 `6203c871…`).

## Schéma du pipeline

```
params.yaml ──────────────┬───────────────┬──────────────────┐
                          v               v                  v
data/transactions.csv → [valider] → [preparer] → data/prepare/{train,test}.csv
                                                 │
                                                 v
                                            [entrainer] → models/model.pkl
                                                 │
                                                 v
                                            [evaluer] → reports/metrics.json, confusion.png
                                                 │
                                                 v
                                 F1 >= seuil_f1 ? ── oui → registre MLflow « fraude-tp2 »
                                                 └─ non → tag statut=refuse, code de sortie 1
```
