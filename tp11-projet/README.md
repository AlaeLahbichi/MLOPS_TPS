# TP 11 - Projet fraude : modele + API REST + applications web et mobile

Un modele de detection de fraude, servi par une API REST, et quatre clients :
un site Flask (modele dans le site), un site Django, une application Flutter et une application React Native
(ces trois-la appellent l'API). Teste sur macOS (le sujet est ecrit pour Windows : `source .venv/bin/activate`
remplace `.venv\Scripts\activate`).

## Prerequis
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r api/requirements.txt flask django requests python-dotenv
Node.js 22+ (React Native), Flutter 3.x + Chrome (Flutter), Docker Desktop (partie D).

## API (dossier api/, port 8000)
Creer `api/.env` (jamais commite) :

    API_KEY=cle-app-mobile-tp11
    ORIGINES_WEB=http://localhost:8081,http://localhost:8082

Lancer l'API, au choix :

    cd api
    uvicorn api.main:app --host 0.0.0.0 --port 8000 --env-file .env
ou dans un conteneur (depuis la racine) :

    docker build -t fraude-api:tp11 api
    docker run -d --name fraude-tp11 -p 8000:8000 --env-file api/.env fraude-api:tp11

`ORIGINES_WEB` liste les pages web autorisees a appeler l'API, separees par des virgules
(8081 Expo, 8082 Flutter web). Apres toute modification de `.env` : redemarrer l'API.
Verification : `cd api && python verifier_cors.py` (8081 et 8082 autorisees, 9999 refusee).

## Applications web (depuis ce dossier)
    Flask v2 (modele dans le site, bornes) : flask --app web_flask/app run --port 5001
    Flask v1 (sans bornes, demonstration) : flask --app web_flask/app_v1 run --port 5002
    Django (appelle l'API)                : cd web_django ; python manage.py migrate
                                            python manage.py runserver 8080
    Historique Django                     : http://localhost:8080/admin/ (python manage.py createsuperuser)

Django lit la cle dans le meme fichier `api/.env` (`web_django/banque/settings.py`, `API_URL` par defaut
`http://localhost:8000/v1/predict`). `banque` = projet de configuration, `fraude` = l'application.

## Application mobile
Parcours choisi : **les deux** (Flutter : `app_fraude/` et React Native : `app_mobile/`).
Adresse et cle de l'API : `app_fraude/lib/config.dart` ou `app_mobile/src/config.js`.

    Flutter      : cd app_fraude ; flutter pub get
                   flutter run -d chrome --web-port 8082 --release   (sans bandeau debug ; ou flutter run sur emulateur)
    React Native : cd app_mobile ; npm install
                   npm run web -- --port 8081                   (ou npx expo start + Expo Go)

Essais sans interface (etape 12) : `dart run bin/essai.dart` (Flutter), `node essai.mjs` (React Native).
Les formulaires sont pre-remplis au hasard (bouton **Actualiser**).

## Contrat
    POST /v1/predict, en-tete X-API-Key
    envoi   : {montant, anciennete, freq_24h, nuit}
    reponse : {fraude, probabilite, version_modele, id_requete}
    codes   : 200 ok, 401 cle absente ou fausse, 422 donnees invalides, 429 trop de requetes
Test : Mme Benali (1800, 30, 4, 1) -> fraude, probabilite 0.9033 avec ce modele (0.8899 dans le sujet).

## Ports
| Service | Port |
|---|---|
| API (uvicorn ou conteneur) | 8000 |
| Flask v2 / Flask v1 | 5001 / 5002 |
| Django | 8080 |
| Expo web (React Native) | 8081 |
| Flutter web | 8082 |
| Serveur muet (`python muet.py`, test 5) | 8998 |

## Livrables
- `bilan-tp11.md` : contrat, tableau Flask/Django, plan de tests, trace.
- `screens/` : captures par plateforme (`flask`, `django`, `flutter`, `react-native`, `api`, `docker`).
