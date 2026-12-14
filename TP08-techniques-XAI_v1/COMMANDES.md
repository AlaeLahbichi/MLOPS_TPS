# TP 8 — Commandes (macOS / zsh)

Tous les scripts sont déjà écrits dans `src/` : pas besoin des blocs `cat > ... << 'EOF'` du PDF.
Lancer **toujours** depuis le dossier du TP (les chemins `data/`, `models/`, `reports/` sont relatifs).

Environnements utilisés :
- `../.venv` (parent) : SHAP, LIME, InterpretML, Fairlearn, MLflow, H2O — parties A et H2O
- `../TP07-.../.venv` : Prefect — étape 14
- Anaconda (`/opt/anaconda3`) : Orange — étape 12

## Partie A — terminal 1

```bash
cd ~/Desktop/TP/TP08-techniques-XAI_v1
source ../.venv/bin/activate

python src/train.py            # recree models/model.pkl (foret du TP 3) + reports/metrics.json
python src/xai_importance.py   # etape 1 : MDI vs permutation
python src/xai_pdp.py          # etape 2 : PDP / ICE      -> reports/pdp_ice.png
python src/xai_local.py        # etape 3 : SHAP local     -> reports/shap_benali.png
python src/xai_global.py       # etape 4 : SHAP global    -> reports/shap_global.png, shap_montant.png
python src/xai_lime.py         # etape 5 : LIME et stabilite
python src/contrefactuel.py    # etape 6 : contrefactuels
python src/fuite.py            # etape 7 : fuite de donnees -> models/model_fuite.pkl
python src/lisibles.py         # etape 8 : logistique et arbres
python src/ebm_monotonie.py    # etape 9 : EBM, monotonie, substitut -> reports/monotonie.png
python src/equite.py           # etape 10 : equite avec Fairlearn
```

## Étape 11 — MLflow

Terminal 2 (laisser ouvert) :

```bash
cd ~/Desktop/TP/TP08-techniques-XAI_v1 && source ../.venv/bin/activate
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db
```

Terminal 1 : compléter la rubrique « Limites connues » de `MODEL_CARD.md`, puis :

```bash
python src/journaliser.py
git add src MODEL_CARD.md reports .gitignore
git commit -m 'xai: explications et fiche modele'
```

Vérifier sur http://127.0.0.1:5000 : expérience `tp8-explicabilite` > Artifacts.

## Étape 12 — Orange (Anaconda)

```bash
/opt/anaconda3/bin/pip install orange3-explain     # une seule fois
/opt/anaconda3/bin/orange-canvas                   # lance Orange
```

Fichiers à ouvrir dans Orange :
- `data/transactions.csv` (fraude en target)
- `data/benali.csv` (le dossier de Mme Benali, déjà prêt)

Enregistrer le workflow sous `workflows/explication-tp8.ows`.

## Étape 13 — H2O

Terminal 3 (laisser ouvert) :

```bash
cd ~/Desktop/TP/TP08-techniques-XAI_v1 && source ../.venv/bin/activate
JAR=$(python -c "import h2o, os; print(os.path.dirname(h2o.__file__))")/backend/bin/h2o.jar
java -jar "$JAR" -port 54321
```

Terminal 1 :

```bash
python src/h2o_xai.py          # -> reports/h2o_shap.png
```

## Étape 14 — Prefect

Terminal 4 (laisser ouvert) :

```bash
cd ~/Desktop/TP/TP07-automatiser-les-workflows-MLOps-Windows_1 && source .venv/bin/activate
prefect server start
```

Terminal 5 :

```bash
cd ~/Desktop/TP/TP08-techniques-XAI_v1
source ../TP07-automatiser-les-workflows-MLOps-Windows_1/.venv/bin/activate
python src/flow_xai.py                                                # vert
python src/flow_xai.py models/model_fuite.pkl data/transactions_fuite.csv   # rouge
```

Les deux exécutions apparaissent sur http://127.0.0.1:4200 (Runs).

## Fin de séance

Ctrl+C dans les terminaux 2, 3 et 4, et fermer Orange.
