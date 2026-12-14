# TP 10 - Bilan

Modele : foret aleatoire models/model.pkl (scikit-learn 1.9.1). Mme Benali : probabilite 0.9033
(le sujet annonce 0.8899 avec un autre jeu d'entrainement). Machine : macOS, Python 3.12.

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane    | p95        |
|---------------------------------|-------|------------|------------|
| Modele charge une seule fois    |    52 |    15.9 ms |    27.7 ms |
| Modele recharge a chaque appel  |    24 |    38.3 ms |    59.4 ms |
| 1 processus, 20 clients         |    71 |   275.7 ms |   335.8 ms |
| 2 processus, 20 clients         |   127 |   154.8 ms |   214.4 ms |

Rapport des medianes (recharge / une fois) : 2.4.
Gain de debit avec 2 processus : x1.8.

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon                                   | Version securisee                              |
|----------------------|--------------------|---------------------------------------------|------------------------------------------------|
| 1 HTTPS              | espion             | cle admin et dossier lus en clair (HTTP)    | octets chiffres TLS (16 03 01..., 17 03 03...) |
| 2 Cle d'API          | dictionnaire       | cle 'admin' trouvee en 11 essais            | 14 essais -> 401, cle de 43 car. non trouvee   |
| 3 Secrets            | docker history     | CLE_API="admin" dans le code ; image mauvaise : ENV API_KEY visible (history, printenv) | cle lue dans os.environ ; image sans cle ni .env |
| 4 Validation         | entrees piegees    | 200 x3 (montant<0, nuit=7, champ role), 500 x3 | 422 x6, modele jamais appele                |
| 5 Limite de debit    | 100 requetes       | 100 x 200, aucune limite                    | 52 x 200 puis 48 x 429 (60/min par cle)          |
| 6 Erreurs discretes  | montant = abc      | 500 + trace complete (chemin, ligne, libs) ; corrige : "Internal Server Error" | 422 JSON, aucune trace |
| 7 Sans privileges    | touch dans models/ | conteneur root : modele_pirate.pkl cree     | utilisateur app : Permission denied           |
| 8 Journal            | lecture des logs   | cle=admin et donnees client au journal      | id, version, proba, duree ; 401/422/429 visibles |
