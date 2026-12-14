# TP 10 - Bilan

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane | p95 |
|---------------------------------|-------|---------|-----|
| Modele charge une seule fois    |       |         |     |
| Modele recharge a chaque appel |        |         |     |
| 1 processus, 20 clients         |       |         |     |
| 2 processus, 20 clients         |       |         |     |

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon | Version securisee |
|----------------------|--------------------|-----------|-------------------|




| 1 HTTPS              | espion             |                        |                    |
| 2 Cle d'API          | dictionnaire       |                        |                    |
| 3 Secrets            | docker history     |                        |                    |
| 4 Validation         | entrees piegees    |                        |                    |
| 5 Limite de debit    | 100 requetes       |                        |                    |
| 6 Erreurs discretes | montant = abc       |                        |                    |
| 7 Sans privileges    | touch dans models/ |                        |                    |
| 8 Journal            | lecture des logs   |                        |                    |
