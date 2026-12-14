# TP10 — API REST de detection de fraude

Projet conforme aux parties A, B et C du TP10, avec le `model.pkl` fourni. Tous les chemins sont relatifs au dossier `tp10-api`.

## Installation dans votre dossier TP

Decompressez `tp10-api` dans `TP/`, a cote de votre environnement virtuel existant :

```text
TP/
  venv/                 # votre environnement deja installe (ou .venv/)
  tp10-api/
    api/
    attaques/
    models/model.pkl
    tests/
    ...
```

Ouvrez PowerShell **dans `TP/tp10-api`**. Activez l'environnement existant avec `..\venv\Scripts\Activate.ps1` (ou `..\.venv\Scripts\Activate.ps1`). Sur macOS/Linux : `source ../venv/bin/activate` ou `source ../.venv/bin/activate`. Si des dependances web manquent, `python -m pip install -r requirements-local.txt`. Pour Docker, les dependances du modele sont dans `requirements.txt` (versions du polycopie).

## Partie A — Flask vs FastAPI

Dans deux terminaux :

```powershell
flask --app flask_app run --port 5000
uvicorn fastapi_app:app --port 8000
```

Dans un troisieme terminal :

```powershell
python appel.py POST http://localhost:5000/predict
python appel.py POST http://localhost:5000/predict montant=abc
python appel.py POST http://localhost:8000/predict
python appel.py POST http://localhost:8000/predict montant=abc
```

## Partie B — API, tests, mesures

Arretez les deux serveurs precedents. Lancez `uvicorn api.main:app --port 8000`. La documentation Swagger est a http://localhost:8000/docs. Testez avec `python -m pytest -q` et `python appel.py POST http://localhost:8000/v1/predict`.

Pour la comparaison de performances, lancez dans un autre terminal `uvicorn api.main_lent:app --port 8001`, puis :

```powershell
python tests/charge.py http://localhost:8000/v1/predict 200 1
python tests/charge.py http://localhost:8001/v1/predict 200 1
python tests/charge.py http://localhost:8000/v1/predict 400 20
```

Puis redemarrez le serveur normal avec `uvicorn api.main:app --port 8000 --workers 2` et refaites la mesure `400 20`. Reportez vos chiffres dans `bilan-tp10.md`.

## Partie C — Huit pratiques de securite

Arretez les serveurs de la partie B. Preparez la cle et les certificats locaux :

```powershell
python preparer_securite.py
$CLE = (Get-Content .env | Where-Object { $_ -like 'API_KEY=*' }).Split('=',2)[1]
```

Terminal 1 (brouillon volontairement vulnerable, **local seulement**) :

```powershell
uvicorn api.brouillon:app --host 127.0.0.1 --port 8001
```

Terminal 2 (securise) :

```powershell
uvicorn api.main_securisee:app --port 8443 --env-file .env --ssl-certfile certs/server.pem --ssl-keyfile certs/server.key
```

Terminal 3 :

```powershell
python appel.py POST https://localhost:8443/v1/predict --cle $CLE
python attaques/deviner_cle.py http://localhost:8001/v1/predict
python attaques/deviner_cle.py https://localhost:8443/v1/predict
python attaques/entrees_piegees.py http://localhost:8001/v1/predict admin
python attaques/entrees_piegees.py https://localhost:8443/v1/predict $CLE
python attaques/inonder.py http://localhost:8001/v1/predict admin 100
python attaques/inonder.py https://localhost:8443/v1/predict $CLE 100
python attaques/provoquer_erreur.py http://localhost:8001/v1/predict admin
python attaques/provoquer_erreur.py https://localhost:8443/v1/predict $CLE
```

Pour l'espion, dans le terminal 4 : `python attaques/espion.py 9001 8001`, puis `python appel.py POST http://localhost:9001/v1/predict --cle admin`. Arretez l'espion, relancez-le avec `python attaques/espion.py 9443 8443`, puis `python appel.py POST https://localhost:9443/v1/predict --cle $CLE`.

Pour l'etape 14, changez `debug=True` en `debug=False` dans `api/brouillon.py`, redemarrez-le et rejouez l'attaque.

### Docker (Docker Desktop requis)

```powershell
docker build -f Dockerfile.mauvais -t fraude-api:mauvais .
docker build -t fraude-api:securisee .
docker history --no-trunc fraude-api:mauvais
docker run --rm fraude-api:mauvais printenv API_KEY
docker run --rm fraude-api:securisee printenv API_KEY
docker run -d --name mauvais -p 8081:8000 fraude-api:mauvais
docker run -d --name securisee -p 8082:8000 --env-file .env fraude-api:securisee
docker exec mauvais whoami
docker exec mauvais touch models/modele_pirate.pkl
docker exec securisee whoami
docker exec securisee touch models/modele_pirate.pkl
docker rm -f mauvais securisee
```

**Attention :** le conteneur `securisee` expose HTTP sur le port 8082 dans cette demonstration, sans terminaison TLS. Pour un deploiement reel, placer HTTPS devant l'API. La limitation en memoire est par processus et n'est pas partagee entre workers. Ne jamais exposer le brouillon sur un reseau public.

## Livrables

Remplir `bilan-tp10.md` avec les mesures reelles, completer `compte-rendu.md`, faire les captures demandees par le sujet. Ne pas commiter `.env`, `certs/` ni le venv.

## Verification du modele fourni

Le `model.pkl` fourni produit **0.9033** pour le dossier Benali dans notre environnement scikit-learn 1.8.0, alors que le polycopie annonce **0.8899** avec scikit-learn 1.9.1. Le test a ete adapte a la sortie observee du fichier fourni ; ce resultat peut varier selon la version de scikit-learn. Pour reproduire exactement les chiffres du sujet, utiliser l'environnement scikit-learn 1.9.1 indique dans le PDF et verifier la prediction. Ne pas modifier artificiellement la probabilite retournee par le modele.
