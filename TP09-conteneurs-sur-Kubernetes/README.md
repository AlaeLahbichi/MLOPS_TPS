# TP 9 — Conteneurs et Kubernetes

Le sous-projet [`fraude-api/`](fraude-api/README.md) contient une API FastAPI, son image Docker et ses manifestes Kubernetes.

## Configuration requise

- Docker Desktop ou Docker Engine pour construire et exécuter l'image.
- Pour Kubernetes : `kubectl` et un cluster local actif (par exemple Docker Desktop Kubernetes ou Minikube). Vérifier le contexte avec `kubectl config current-context`.
- Les dépendances Python sont définies dans `fraude-api/requirements.txt`; le modèle requis est fourni sous `fraude-api/models/model.pkl`.
- Utiliser le dossier `fraude-api` comme contexte de build Docker. Vérifier le port déclaré dans le manifeste et le port-forward avant d'appeler l'API.

## Démarrage

Depuis `fraude-api/` : `docker build -t fraude-api .`. Les commandes `kubectl apply` et de vérification sont à exécuter depuis ce même dossier contre le cluster configuré. Voir le README du sous-projet pour les commandes exactes.
