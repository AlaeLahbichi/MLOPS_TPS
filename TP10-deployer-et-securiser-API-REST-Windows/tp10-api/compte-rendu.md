# TP 10 - Compte rendu : reponses aux questions

**1. Flask 500 contre FastAPI 422 (étape 2) : lequel aide le développeur de l'application cliente, et pourquoi ?**

FastAPI. Le code **422** indique que c'est la requête du client qui est fausse (famille 4xx). Le corps JSON nomme le champ (`loc: ["body","montant"]`), le type d'erreur (`float_parsing`) et la valeur reçue (`"abc"`) : le développeur sait exactement quoi corriger, et son programme peut traiter l'erreur automatiquement. Le **500** de Flask dit seulement que le serveur a planté (5xx), avec une page HTML sans aucune indication du champ fautif. Le client ne sait pas si l'erreur vient de lui ou du serveur, et risque de réessayer pour rien.

**2. Différence entre les codes 404, 405 et 422 obtenus à l'étape 4.**

- **404 Not Found** : l'adresse n'existe pas. `POST /predict` : l'ancienne route sans `/v1` a disparu.
- **405 Method Not Allowed** : l'adresse existe, mais pas avec cette méthode. `GET /v1/predict` alors que la route n'accepte que `POST`.
- **422 Unprocessable Content** : bonne adresse et bonne méthode, mais le contenu viole le schéma. `montant=-5` donne `greater_than` ; `pays=MA` donne `extra_forbidden`.

Les trois sont des erreurs du client (4xx), détectées à des moments différents : le routage (404), puis la méthode (405), puis la validation du corps (422).

**3. Les deux médianes de l'étape 6, leur rapport. Pourquoi les tests passent-ils avec `main_lent.py` ? Quel test aurait détecté le problème ?**

Modèle chargé une seule fois : **15,9 ms** de médiane (52 req/s). Modèle rechargé à chaque appel : **38,3 ms** (24 req/s). Le rapport est de **2,4** : le rechargement rend chaque requête 2,4 fois plus lente et divise le débit par deux. À chaque appel, il faut relire et désérialiser un fichier de 6,7 Mo (une forêt entière), ce qui coûte plus cher que la prédiction elle-même.

Les cinq tests passent quand même, car ce sont des tests **fonctionnels** : ils vérifient *ce que* l'API répond (codes, probabilité, version), jamais *en combien de temps*. Le modèle rechargé renvoie exactement la même probabilité (0,9033). Seul un **test de performance (ou de charge)** l'aurait détecté : par exemple un test qui envoie 100 requêtes et vérifie que la médiane ou le p95 reste sous un seuil (`assert mediane < 25 ms`), ou `tests/charge.py` lancé en intégration continue avec un débit minimal exigé.

**4. Les deux débits de l'étape 7. Avec `--workers 2`, la limite de 60 requêtes par minute est-elle encore respectée exactement ? Pourquoi ?**

Avec 20 clients simultanés : **71 req/s** avec 1 processus (médiane 275,7 ms), **127 req/s** avec 2 processus (médiane 154,8 ms). Le débit est multiplié par 1,8 et la latence presque divisée par deux.

Non, la limite n'est plus exacte. Le compteur `appels` est un dictionnaire **en mémoire, propre à chaque processus**. Chaque worker tient son propre compte, et c'est le système qui répartit les requêtes entre eux. Une même clé peut donc obtenir jusqu'à **2 × 60 = 120 requêtes par minute**, et le nombre exact de réponses 429 dépend de cette répartition. Pour une limite exacte, il faut un compteur partagé (Redis) ou une limite appliquée en amont par la passerelle (Nginx, API gateway).

**5. Une clé de 43 caractères aléatoires aurait-elle été protégée en HTTP ? Que faut-il donc toujours combiner ?**

Non. L'espion ne devine pas la clé, il la **lit** : l'en-tête `X-API-Key` passe en clair, quelle que soit sa longueur, et il peut la réutiliser tout de suite. Une clé longue protège contre la **devinette** (étape 10) ; HTTPS protège contre l'**écoute** (étape 9). Il faut toujours combiner une **clé forte et aléatoire** avec **HTTPS (TLS)**, et y ajouter un stockage correct du secret (pratique 3).

**6. Les 401 ne sont pas comptés par `limiter_debit` : un attaquant peut essayer des millions de clés. Proposez une protection.**

Il faut limiter aussi les **échecs**, en comptant **par adresse IP** plutôt que par clé. Par exemple, une dépendance placée *avant* `verifier_cle` compte les 401 de chaque IP dans une fenêtre glissante. Au-delà d'un seuil (10 échecs par minute, par exemple), elle répond 429 et bloque l'IP pendant une durée croissante (backoff exponentiel, liste de blocage temporaire, comme fail2ban). En production, on applique cette limite par IP dans la passerelle, Nginx ou le WAF, avec un compteur partagé (Redis), et on déclenche une alerte sur les rafales de 401 du journal (pratique 8). La clé de 43 caractères reste impossible à deviner, mais ces essais consomment quand même le service.

**7. Pourquoi `.env` figure-t-il dans `.gitignore` et dans `.dockerignore` ? Où placer la clé en production ?**

Ce sont deux fuites différentes :
- `.gitignore` empêche de commiter la clé. Sinon, elle resterait pour toujours dans l'historique Git, lisible par quiconque clone le dépôt.
- `.dockerignore` empêche qu'un `COPY` place `.env` dans une couche de l'image, que n'importe qui ayant l'image peut extraire (`docker history`, `docker save`).

Le notebook vérifie les deux : `git ls-files` ne contient ni `.env` ni `certs/`, et `/app/.env` n'existe pas dans l'image `fraude-api:securisee`. En production, la clé vient d'un **gestionnaire de secrets** (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, secrets Kubernetes ou Docker). Elle est injectée au lancement comme variable d'environnement ou fichier monté, jamais écrite dans le code ni dans l'image.

**8. Le brouillon a renvoyé une probabilité pour `nuit = 7`. Pourquoi est-ce plus dangereux qu'une erreur 500 ?**

Une erreur 500 se voit : le client sait que la requête a échoué, et l'erreur apparaît dans les journaux et dans la supervision. Une réponse **200 avec une probabilité** pour une donnée absurde est une **erreur silencieuse**. Le modèle n'a jamais vu `nuit = 7`, sa réponse (0,9033 ici) n'a aucun sens, mais elle a l'air valide et sera utilisée pour décider de bloquer ou d'accepter un paiement. Personne ne s'en rend compte. Un attaquant peut aussi chercher des valeurs hors domaine qui font passer une fraude sous le seuil de 0,5 : le montant négatif a donné 0,4957, donc « pas de fraude ». Mieux vaut une API qui refuse (422) qu'une API qui se trompe sans le dire.

**9. Parmi les 8 pratiques, lesquelles sont assurées par le code de l'API, et lesquelles par la façon de la déployer ?**

| Assurées par le **code** de l'API | Assurées par le **déploiement** (serveur, conteneur, réseau) |
|---|---|
| 2 Clé d'API (`APIKeyHeader`, `secrets.compare_digest`) | 1 HTTPS (uvicorn `--ssl-certfile`, ou Nginx / passerelle avec un certificat reconnu) |
| 4 Validation (schéma `Transaction`, `Field`, `extra="forbid"`) | 3 Secrets (`.env` ou coffre, `--env-file`, `.gitignore` / `.dockerignore`, rien dans l'image) |
| 5 Limite de débit (`limiter_debit`) | 7 Conteneur sans privilèges (`useradd` + `USER app` dans le Dockerfile) |
| 6 Erreurs discrètes (`debug=False`, réponses 422 sobres) | |
| 8 Journal sans données personnelles (`journal.info(id, version, proba, durée)`) | |

Certaines pratiques relèvent des deux. La 3 demande aussi au code de lire `os.environ["API_KEY"]` au lieu d'écrire la clé en dur. La 5 est dans le code ici, mais doit passer à l'infrastructure (passerelle, Redis) dès qu'il y a plusieurs processus (question 4). La 8 dépend du code (ce qu'on écrit) et du déploiement (où sont stockés les journaux, qui y accède, quelles alertes).
