# TP 8 — Explicabilité et équité (XAI)

Exemples de SHAP, LIME, PDP/ICE, explications contrefactuelles, équité et détection de fuite de cible sur les données de `data/`.

## Configuration

- Python 3.10 ou 3.11 recommandé ; créer puis activer un venv dans ce dossier.
- Installer `numpy`, `pandas`, `scikit-learn`, `joblib`, `matplotlib`, `shap`, `lime`, `fairlearn`, `interpret`, `h2o`, `mlflow` et `prefect` selon les exercices lancés.
- H2O requiert Java. Vérifier `java -version` avant les exercices H2O.
- Scripts à lancer depuis la racine du TP. Les fichiers CSV sont des entrées d'exemple ; modèles, graphiques et rapports sont produits dans les dossiers correspondants.
- Lire `MODEL_CARD.md` avant d'utiliser les modèles fournis ; les CSV contenant une fuite de cible sont des exemples pédagogiques.

## Démarrage

Commencer par `python src/train.py`, puis lancer les scripts `src/xai_*.py` selon la partie voulue. Les commandes propres au TP sont dans [`COMMANDES.md`](COMMANDES.md). MLflow et Prefect ne sont requis que pour les parties qui les utilisent.
