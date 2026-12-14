# TP 11 - Bilan

Parcours mobile : **Flutter et React Native** (les deux)          Appareil : **navigateur** (Chrome, format iPhone 390x844)
API : conteneur Docker `fraude-tp11` (image `fraude-api:tp11`, lancee avec `--env-file .env`).

> Avec ce modele, Mme Benali obtient **0.9033** (le sujet annonce 0.8899 : autre entrainement du modele).
> Le chiffre est le meme partout (Flask, Django, Flutter, React Native) : c'est le meme `model.pkl`.

## Contrat (etape 3)
`POST /v1/predict`, en-tete `X-API-Key`.

| Champ envoye | Type | Bornes |   | Champ renvoye | Type |
|--------------|------|--------|---|---------------|------|
| `montant` | float | > 0 et <= 1 000 000 (MAD) | | `fraude` | bool |
| `anciennete` | int | 0 a 600 (mois) | | `probabilite` | float (0 a 1, 4 decimales) |
| `freq_24h` | int | 0 a 500 | | `version_modele` | str (ex. `1.0.0`) |
| `nuit` | int | 0 ou 1 | | `id_requete` | str (8 caracteres, ex. `ddf16a6e`) |

Champ inconnu refuse (422). Codes : **200** prediction ; **401** cle absente ou fausse ;
**422** donnees invalides ; **429** trop de requetes.

## Flask et Django (etapes 4 a 9)
| Test | Flask v1 (sans bornes) | Flask v2 (bornes) | Django (appelle l'API) |
|---|---|---|---|
| Mme Benali | 🚨 Fraude probable, 0.9033 | 🚨 Fraude probable, 0.9033 | 🚨 Fraude probable, 0.9033, modele 1.0.0, ref. b084a15e |
| montant = -5 | ✅ Transaction normale, 0.4957 : **verdict absurde** sur une donnee impossible | ⚠️ Valeur hors bornes : montant | refuse par le formulaire : « Assurez-vous que cette valeur est superieure ou egale a 0.01. » (aucun appel a l'API) |
| API arretee | (sans objet : modele dans le site) | (sans objet) | ⚠️ Service de prediction indisponible, reessayez plus tard. |

Captures : `screens/flask/01..04`, `screens/django/01..04`, `screens/docker/07_test4_conteneur_arrete_django.png`.

## Plan de tests (etape 17)
| # | Test | Message attendu | Obtenu (Flutter et React Native) | Capture (`screens/`) |
|---|---|---|---|---|
| 1 | Mme Benali | verdict, 0.8899, version, reference | 🚨 Fraude probable · 📊 0.9033 · 🧠 modele 1.0.0 · 🔖 ref. (ex. ddf16a6e) | `react-native/02_etat3_resultat_benali.png`, `flutter/02_etat3_resultat_benali.png`, `docker/01..02` |
| 2 | montant = -5 | Donnees saisies invalides. | Donnees saisies invalides. | `react-native/03_etat4_erreur_montant_-5.png`, `flutter/03_...` |
| 3 | mauvaise cle | Application non autorisee. | Application non autorisee. | `react-native/04_test3_mauvaise_cle.png`, `flutter/04_...` |
| 4 | conteneur arrete | Pas de connexion / Service indisponible | ⚠️ Pas de connexion au service. (apps) · ⚠️ Service de prediction indisponible, reessayez plus tard. (Django) | `docker/05_..._react_native.png`, `docker/06_..._flutter.png`, `docker/07_..._django.png` |
| 5 | API muette | Le service ne repond pas, reessayez. | bouton grise ~8 s puis « Le service ne repond pas, reessayez. » | `react-native/06_test5_api_muette.png`, `flutter/06_...` |
| 6 | sans CORS (web) | Pas de connexion au service. | Pas de connexion au service. + console « blocked by CORS policy » | `react-native/08_test6_sans_cors.png`, `flutter/08_...`, `api/03_test6_console_cors_bloque.png` |
| 7 | Django, montant -5 | refuse, aucune ligne dans le journal | refuse par le formulaire, aucune ligne `prediction` dans le journal | `django/02_montant_-5_refuse.png` |
| 8 | mode avion (tel.) | Pas de connexion au service. | non joue : tests faits dans le navigateur, sans telephone | - |

Aucun test ne produit d'ecran blanc ni de bouton bloque : l'application reste utilisable apres chaque panne.

## Trace (etape 16)
Prediction faite dans chaque client, retrouvee dans `docker logs fraude-tp11` :

| Client | Reference affichee | Ligne du journal |
|---|---|---|
| React Native | `ddf16a6e` | `16:53:05,936 INFO prediction id=ddf16a6e version=1.0.0 proba=0.9033 duree_ms=39.0` (precedee de `OPTIONS /v1/predict 200`) |
| Flutter | `fa0ab4a5` | `16:53:24,166 INFO prediction id=fa0ab4a5 version=1.0.0 proba=0.9033 duree_ms=92.0` |
| Django | `b084a15e` | `16:53:32,870 INFO prediction id=b084a15e version=1.0.0 proba=0.9033 duree_ms=28.2` (pas d'OPTIONS : appel serveur a serveur ; aussi visible dans l'admin) |

Le journal ne contient aucune donnee personnelle : identifiant, version, probabilite et duree seulement.
Captures : `screens/docker/04_docker_logs_trace.png` (et `.txt`), `screens/api/02_trace_journal_api.png`.
