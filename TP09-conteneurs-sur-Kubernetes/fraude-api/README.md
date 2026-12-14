# API de fraude — TP 9

API FastAPI dockerisée, déployable avec les manifestes dans `k8s/`.

## Configuration et exécution

Docker est requis pour l'image. Pour le déploiement Kubernetes, installer `kubectl`, démarrer un cluster et choisir son contexte. Le modèle `models/model.pkl` doit rester disponible dans l'image.

```bash
docker build -t fraude-api .
docker run --rm -p 8000:8000 fraude-api
```

Pour Kubernetes, depuis ce dossier : `kubectl apply -f k8s/`, puis `kubectl get pods,services`. Le service est interne au cluster ; pour un test local : `kubectl port-forward service/fraude-api 8000:80`. Consulter `/docs` sur `http://localhost:8000/docs`.
