# TP 1 — Découvrir la boîte à outils MLOps

Installation de la chaîne MLflow + DVC, suivi d'exécutions, registre de modèles avec alias, premier contact avec DVC et script d'automatisation.

## Environnement (partagé TP 1 à 5)

Ce TP utilise le `.venv` unique créé à la racine du dépôt :

```bash
cd ..                                   # racine du depot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-tp01-05.txt
cd TP01-decouverte-boite-a-outils-MLOps
```

## Lancer le TP

```bash
# terminal 1 : serveur de suivi (laisser ouvert)
mlflow server --host 127.0.0.1 --port 5000 \
  --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts

# terminal 2
./run_tp1.sh                 # etapes 1, 3 et 4 : donnees + 5 entrainements
python src/enregistrer.py    # etape 5 : meilleure execution -> registre fraude-tp1@production
python src/recharger.py      # etape 6 : rechargement par alias
```

L'étape 7 (DVC) a été jouée dans un dépôt Git temporaire pour ne pas imbriquer un dépôt dans ce dépôt : le pointeur obtenu est [data/transactions.csv.dvc](data/transactions.csv.dvc). Le CSV lui-même n'est pas suivi par Git ; `python donnees.py` le régénère à l'identique (graine fixe, même md5).

## Contenu

| Fichier | Rôle |
|---|---|
| `donnees.py` | génère `data/transactions.csv` (5 000 lignes, 568 fraudes) |
| `src/train.py` | entraînement RandomForest instrumenté (autolog + `f1_test`) |
| `src/enregistrer.py` | enregistre la meilleure exécution et pose l'alias `production` |
| `src/recharger.py` | recharge `models:/fraude-tp1@production` et prédit |
| `run_tp1.sh` | rejoue le TP en une commande |
| `reports/` | sorties réellement obtenues à chaque étape |
| `COMPTE_RENDU.md` | résultats et réponses aux questions |
