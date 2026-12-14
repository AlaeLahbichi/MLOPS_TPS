# TP 10 — Déployer et sécuriser une API REST

Le projet exécutable est dans [`tp10-api/`](tp10-api/README.md). Le notebook et le PDF à la racine contiennent le support du TP.

## Configuration

- Python 3 et Docker Desktop si tu réalises la partie conteneurs.
- Installer les dépendances depuis `tp10-api/requirements.txt` dans un environnement virtuel créé dans ce sous-dossier.
- Pour les démonstrations sécurisées, créer localement `.env` et certificats avec `python preparer_securite.py` dans `tp10-api/`. Ne pas commiter ces secrets ni `certs/`.
- Le CSV `ventes_tensorflow_tp24.csv` sert au travail du notebook ; garder le chemin du fichier cohérent avec le répertoire de travail.

Les étapes d'installation, de lancement, les ports et les tests sont documentés dans `tp10-api/README.md`.
