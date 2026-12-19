# TP 5 — Explorer les plateformes AutoML et low-code

On compare quatre façons d'obtenir un modèle de fraude : le réglage manuel (TP 3), FLAML (AutoML en Python), Orange et KNIME (low-code).

## Environnement (partagé TP 1 à 5)

```bash
source ../.venv/bin/activate      # .venv racine : FLAML, Orange3 et PyQt5 y sont deja installes
```

Différence avec le sujet : Orange est installé dans le **même** environnement que le reste (le sujet proposait `~/orange-env`). Les versions sont compatibles et épinglées dans `../requirements-tp01-05.txt`. Pour lancer l'interface : `python -m Orange.canvas workflows/fraude-tp5.ows`.

## Lancer

```bash
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts   # terminal 1
python src/reference.py                       # etape 1
for b in 10 60 120; do python src/automl.py $b; done   # etape 2 (MLflow : tp5-automl)
python src/inspecter_automl.py                # etape 3 -> reports/flaml.log
python src/orange_workflow.py                 # etapes 4 a 6 rejouees avec la bibliotheque Orange
python src/construire_ows.py                  # regenere workflows/fraude-tp5.ows
python src/verifier_ows.py                    # recharge le .ows hors ecran et affiche Test and Score
```

## Partie A, Orange

- `workflows/fraude-tp5.ows` : le workflow complet de la capture du sujet (14 widgets, 16 liens), avec les réglages File (cible `fraude`), Data Sampler (75 %, réplicable, stratifié), Preprocess (standardisation) → kNN, Random Forest (100 arbres, réplicable), Test and Score (test on test data, cible 1) et Save Model. Il a été généré par `src/construire_ows.py`, puis rechargé et exécuté par `src/verifier_ows.py` : les scores sont identiques au sujet (`reports/etape6_verification_ows.txt`).
- `models/fraude-gb.pkcls` : le Gradient Boosting entraîné sur Data Sample.
- À l'ouverture du `.ows`, Orange peut demander d'autoriser les réglages enregistrés (format pickle). Si le fichier CSV n'est pas trouvé, rechoisissez `data/transactions.csv` dans le widget File.

## Partie B, KNIME

KNIME Analytics Platform n'était pas installé sur le poste d'exécution : la partie B est décrite dans [COMPTE_RENDU.md](COMPTE_RENDU.md#partie-b--knime-étapes-7-à-10) et ses résultats restent à mesurer (lignes « à mesurer » dans `reports/comparatif.md`).
