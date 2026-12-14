# Projet « Médicaments » — princeps ou générique ?

Prédire si un médicament du référentiel CNOPS 2014 est un générique (1) ou un princeps (0),
puis le livrer avec MLflow : suivi des essais, pipeline validé, registre, alias, service HTTP.

## Relancer le projet en trois commandes

Le venv utilisé est le `.venv` partagé à la racine `TP/` (activé d'abord : `source ../../.venv/bin/activate`).

```bash
pip install -r requirements.txt                                                   # 1. dépendances
mlflow server --backend-store-uri sqlite:///mlflow.db \
  --artifacts-destination ./mlartifacts --host 127.0.0.1 --port 5000              # 2. serveur (terminal dédié)
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000 && python pipeline.py            # 3. pipeline
```

## Toutes les commandes, phase par phase

| Phase | Commande |
|---|---|
| A | `python src/explorer.py` |
| B | `python src/comparer.py` |
| C refus | `python pipeline.py --algo regression_logistique; echo $?` |
| C accepté | `python pipeline.py` |
| C MLproject | `mlflow run . -P algo=gradient_boosting_simple --env-manager local --experiment-name medicaments-pipeline` |
| D registre | `python src/registre.py` |
| D service | `mlflow models serve -m "models:/medicament-generique@production" -p 8000 --host 127.0.0.1 --env-manager local` |
| D requêtes | `python src/appeler_service.py` (ou `bash src/requetes.sh`) |
| Bonus | `python src/comparer.py --sans-variable-groupe`, `python src/comparer.py --avec-texte`, `python src/bonus_groupes.py` |

Interface MLflow : http://127.0.0.1:5000

## Arborescence

```
data/brut/        XLSX officiel (530 243 octets, MD5 68a57c72d5eeb4c5256fba3322393d32)
data/prepare/     train.csv, test.csv (étape préparer)
src/donnees.py    fonction unique preparer() : brut -> 11 variables float64 + cible
src/modeles.py    fabrique d'algorithmes (scaler dans un Pipeline si nécessaire)
src/explorer.py   phase A
src/comparer.py   phase B
src/preparer.py, src/entrainer.py, src/evaluer.py   les 3 étapes (phase C)
src/registre.py, src/appeler_service.py, src/requetes.sh   phase D
src/bonus_groupes.py   bonus GroupShuffleSplit
pipeline.py       run parent + 3 enfants, règle de validation, registre
params.yaml       tous les réglages (seuil compris)
models/ reports/  modèle, metrics.json, matrice de confusion, sorties des commandes
```

## Archive à rendre

```bash
cd .. && zip -r projet-medicaments.zip projet-medicaments -x "*/mlflow.db" "*/mlartifacts/*" "*/mlruns/*" "*/__pycache__/*" "*/.venv/*"
```
