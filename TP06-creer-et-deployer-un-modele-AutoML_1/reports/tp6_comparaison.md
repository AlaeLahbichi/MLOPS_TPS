| Critere              | Manuel (TP 3) | H2O AutoML                  | FLAML         |
|----------------------|---------------|-----------------------------|---------------|
| F1 sur le jeu test   | 0.8669        | 0.8571                      | 0.8561        |
| Modele retenu        | foret 300     | Stacked Ensemble BestOfFam. | LightGBM      |
| Latence mediane      | ...           | 223 a 235 ms                | 2.2 ms        |
| Latence p95          | ...           | 248 a 449 ms                | 3.0 ms        |
| Taille du modele     | 7.8 Mo        | 2.6 Mo (dossier MLflow)     | 44 Ko (.pkl)  |
| Dependances en prod  | Python        | Python + Java 17            | Python        |
|                      |               | + serveur H2O demarre       |               |
| Explicabilite        | moyenne       | faible (ensemble de modeles)| bonne (1 seul modele, importances) |

Notes (poste Mac Apple Silicon, H2O 3.46.0.12, MLflow 3.17.1, FLAML 2.7.0) :
- XGBoost n'est pas disponible dans H2O sur Apple Silicon : le classement contient
  GBM, GLM, DRF, XRT et 2 ensembles, d'ou des scores differents de l'enonce.
- Deux lancements de l'AutoML H2O ont donne exactement les memes scores (seed + max_models).
- Panne etape 7 : HTTP 400, H2OKeyNotFoundArgumentException,
  Object 'StackedEnsemble_BestOfFamily_1_AutoML_1_...' not found. Le service FLAML n'est pas affecte.
