# Compte rendu — TP 5 : Explorer les plateformes AutoML et low-code

Réalisé par : Alae Lahbichi (5IASDR4). Environnement partagé : `../requirements-tp01-05.txt` (FLAML 2.8.0, Orange3 3.41.0, MLflow 3.18.2).

## Étapes 1 à 3 : référence et FLAML

| | Obtenu | Sujet |
|---|---|---|
| Référence logistique | F1 0.7407 | 0.7407 |
| FLAML 10 s | lgbm, F1 **0.8736** | lgbm, 0.855x |
| FLAML 60 s | lgbm, F1 0.8636 | lgbm, 0.8636 |
| FLAML 120 s | lgbm, F1 0.8636 (même configuration qu'à 60 s) | lgbm, 0.864x |

Les trois recherches sont tracées dans MLflow, expérience `tp5-automl` (paramètres `outil`, `budget_s`, `modele_retenu` ; métriques `f1`, `duree_s`).

- **Rendement décroissant, poussé à l'extrême** : 12 fois plus de calcul (10 s → 120 s) n'apporte rien, et le F1 de test baisse même d'un point. FLAML choisit sur sa **validation interne**, pas sur le test. Entre 10 s et 60 s, il a trouvé une configuration légèrement meilleure en validation (155 arbres au lieu de 64) qui généralise un peu moins bien sur nos 1 250 lignes. L'écart (environ 0.01, soit 1 ou 2 fraudes) reste dans le bruit. À 120 s, la recherche n'a rien trouvé de mieux.
- **Étape 3 (audit)** : modèles essayés `['lgbm', 'rf', 'xgboost', 'extra_tree', 'xgb_limitdepth', 'sgd', 'lrl1']`. Meilleure configuration : lgbm avec 155 arbres, 4 feuilles, `learning_rate` 0.61. Le meilleur essai s'entraîne en 0.1 s. `reports/flaml.log` contient 10 lignes : par défaut (`log_type='better'`), FLAML n'écrit que les essais qui **améliorent** le meilleur score, pas tous les essais.

## Partie A : Orange (étapes 4 à 6)

Je n'ai pas cliqué dans l'interface : j'ai rejoué le workflow avec la bibliothèque Orange, en créant les learners à partir des widgets eux-mêmes (`src/orange_workflow.py`), donc avec leurs réglages par défaut exacts. Le fichier `workflows/fraude-tp5.ows` a ensuite été généré, rechargé et exécuté dans le moteur Orange (`src/verifier_ows.py`). Tous les chiffres sont **identiques au sujet**.

Partage : 3 750 / 1 250 lignes, dont 142 fraudes dans le test.

| Modèle | AUC | CA | F1 (étape 5) | F1 (étape 6) |
|---|---|---|---|---|
| Logistic Regression | 0.979 | 0.952 | 0.781 | 0.781 |
| kNN | 0.825 → 0.964 | 0.904 → 0.951 | **0.478** | **0.780** (avec Preprocess, standardisation) |
| Tree | 0.845 | 0.950 | 0.756 | 0.756 |
| Random Forest | 0.977 → 0.984 | 0.958 → 0.963 | 0.813 | **0.833** (100 arbres) |
| Gradient Boosting | 0.989 | 0.965 | 0.837 | 0.837 |

Matrice de confusion du Gradient Boosting :
```
          prédit 0  prédit 1  total
réel 0       1093        15   1108
réel 1         29       113    142
```
113 fraudes détectées sur 142, 29 manquées, 15 fausses alertes. `models/fraude-gb.pkcls` pèse 138 Ko (le sujet annonce environ 320 Ko ; la taille dépend de la version d'Orange).

## Partie B : KNIME (étapes 7 à 10)

**Non exécutée** : KNIME Analytics Platform n'est pas installé sur le poste où le TP a été réalisé. C'est une application graphique de plusieurs centaines de Mo, et seul un ancien workspace subsiste. Je n'ai pas inventé de résultats : les lignes KNIME du tableau comparatif sont marquées « à mesurer ». Voici le workflow à construire (14 nœuds) :

1. `CSV Reader` (`data/transactions.csv`) → `Number to String` (colonne `fraude` uniquement) → `Table Partitioner` (relatif 75 %, stratifié sur `fraude`, graine 42).
2. Trois couples Learner → Predictor, avec l'apprentissage sur le port haut et la prédiction sur le port bas : Logistic Regression ; Random Forest (100 modèles, static random seed, *Append individual class confidences*) ; Gradient Boosted Trees (réglages par défaut).
3. Un `Scorer` par Predictor : First column = `fraude`, Second = `Prediction (fraude)`. On relève la F-measure de la classe 1 dans *Accuracy statistics*. Points de contrôle : 1 250 lignes, dont 142 de classe 1 et 1 108 de classe 0.
4. Composant `AutoML` du KNIME Hub (Examples > 00_Components > Automation), cible `fraude`, classe positive 1, métrique F-measure, sans Deep Learning ni H2O → `Workflow Writer` vers `models/knime-automl`. Export du workflow : `tp5-fraude.knwf`.

Résultats attendus : des F1 du même ordre que dans Orange (0.75 à 0.85).

## Étape 11 : tableau comparatif

Voir [reports/comparatif.md](reports/comparatif.md), avec les commentaires sur le contexte d'usage de chaque approche.

## Questions

**1. kNN : 0.904 d'exactitude (CA) mais 0.478 de F1. Pourquoi, et pourquoi la normalisation le fait passer à 0.780 ?**
Les classes sont déséquilibrées : il y a 11 % de fraudes. Un modèle qui répond toujours « pas de fraude » obtient déjà 0.886 d'exactitude. Le CA est donc dominé par la classe majoritaire, alors que le F1 de la classe 1 mesure précisément la détection des fraudes : le kNN n'en trouvait que 39 % (rappel 0.387). La cause est que kNN repose sur des **distances**. Sans normalisation, `montant` (des centaines, voire des milliers de dirhams) écrase `anciennete` (0 à 120), `freq_24h` (1 à 10) et `nuit` (0/1) : les voisins sont choisis presque uniquement sur le montant. Après standardisation (μ = 0, σ² = 1), chaque variable pèse à égalité et le kNN rejoint la régression logistique (F1 0.780, rappel 0.761, AUC 0.825 → 0.964).

**2. Sans « Replicable training », le F1 de la forêt change à chaque exécution. Pourquoi est-ce un problème en MLOps, et quels réglages équivalents ?**
Une exécution non reproductible empêche de savoir si un écart de métrique vient d'un changement réel (code, données, paramètres) ou du hasard. On ne peut ni comparer deux versions honnêtement, ni rejouer un modèle en audit, ni déboguer une régression. Une règle de validation (seuil de F1) pourrait même accepter ou refuser le même modèle selon le tirage (0.806 contre 0.821 dans le sujet). Réglages équivalents : dans KNIME, *Use static random seed* (Random Forest Learner) et *fixed random seed* (Table Partitioner) ; dans scikit-learn, `random_state=42` (modèle et `train_test_split`) ; dans FLAML, `seed=…` dans `AutoML.fit()`, avec une recherche qui reste dépendante du temps : fixer `max_iter` plutôt que `time_budget` pour une reproductibilité stricte.

**3. Gradient Boosting : 29 fraudes manquées et 15 fausses alertes. Laquelle coûte le plus cher, et quel réglage déplace l'équilibre ?**
Les **fraudes manquées** (faux négatifs). Avec les coûts du TP 2 (1 000 MAD contre 50 MAD), elles représentent 29 000 MAD contre 750 MAD de fausses alertes. Le réglage est le **seuil de décision** sur la probabilité de fraude. En l'abaissant sous 0.5, on détecte plus de fraudes au prix de plus de fausses alertes : au TP 2, défi 2, le seuil optimal en coût était de 0.06. On peut aussi pondérer les classes (`class_weight`) ou optimiser directement une métrique de coût. Dans Orange, on lit les probabilités dans `Predictions` ; dans KNIME, on utilise le nœud *Rule Engine* sur la confiance de classe 1, ou un *Binary Classification Inspector*.

**4. Pourquoi KNIME exige-t-il `Number to String` ? Quel est l'équivalent dans Orange, et que se passe-t-il si on l'oublie ?**
Les learners de classification de KNIME demandent une cible **nominale**. Une colonne d'entiers est vue comme une quantité et n'apparaît pas dans la liste *Target column*. L'équivalent dans Orange est de passer `fraude` en **categorical** avec le rôle **target** dans le widget File. Si on l'oublie dans Orange, `fraude` reste numérique et Orange fait de la **régression** : Test and Score affiche MSE et RMSE au lieu de F1, et les « prédictions » sont des valeurs continues. Dans KNIME, le Learner refuse simplement la configuration (feu rouge).

**5. Composant AutoML de KNIME contre FLAML : qu'est-ce qui est automatisé, qu'est-ce qui reste à votre charge, et quelle trace laisse chacun ?**
- **Automatisé dans les deux** : le choix de la famille de modèles et l'optimisation des hyperparamètres, puis la sélection du meilleur selon la métrique choisie. Le composant KNIME prépare aussi les données (encodage, valeurs manquantes), fait son propre partage 80/20 stratifié et livre un **workflow de déploiement** (prétraitement + modèle). FLAML gère le budget de temps et la stratégie de recherche (coût-efficacité).
- **À votre charge** : définir la cible et la métrique pertinente (le F1 et non l'exactitude), garder un jeu de test indépendant, fixer les graines, juger si le gain vaut le coût, documenter, versionner et déployer. Dans FLAML, il faut aussi coder la préparation et la journalisation MLflow.
- **Traces** : FLAML écrit un journal des essais (`log_file_name`, une ligne JSON par essai améliorant), garde `best_config`, `estimator_list` et `best_config_train_time`, et notre script ajoute l'exécution MLflow. KNIME affiche dans sa vue le classement des modèles et leurs scores, et garde le workflow exporté (`.knwf`), mais pas l'historique détaillé des essais d'hyperparamètres.

**6. Comment versionner `fraude-tp5.ows`, `tp5-fraude.knwf` et `fraude-gb.pkcls` ? Que manque-t-il à Orange et KNIME pour servir le modèle en production ?**
- `fraude-tp5.ows` est un fichier **XML texte** qui décrit les widgets, les liens et les réglages : on le versionne avec **Git**, comme du code, et les diffs restent lisibles.
- `tp5-fraude.knwf` est une **archive zip** binaire : un diff Git est illisible. On peut le versionner avec Git si l'archive reste petite, mais le mieux est de versionner le dossier de workflow décompressé, ou de passer par **DVC** si l'archive est grosse.
- `fraude-gb.pkcls` est un **modèle binaire** (pickle Orange) : il va dans **DVC** (`dvc add models/fraude-gb.pkcls`), et Git ne suit que le pointeur `.dvc`. On peut aussi l'enregistrer dans le registre MLflow pour avoir versions et alias.
- **Ce qui manque** : un **service d'inférence** (API REST), un **registre** avec versions et alias, la gestion de l'environnement d'exécution, le monitoring et le déploiement automatisé. Orange s'arrête au fichier `.pkcls` : il faut le recharger en Python avec Orange installé pour le servir. KNIME Analytics Platform ne fait que construire et exécuter localement : la mise en service REST, la planification et la gestion des versions relèvent de **KNIME Business Hub**, payant.

**7. Le réglage manuel (0.8669) et FLAML (0.8636) battent Orange et KNIME : est-ce que cela remet en cause le low-code ? Pour quel public et quel usage ?**
Non. L'écart de 0.03 tient surtout aux **réglages par défaut** (RF à 10 arbres, GB non optimisé) et à des **partages différents** (stratifié ou non), pas à une limite des outils : la RF d'Orange passe de 0.813 à 0.833 avec un seul réglage. Le low-code apporte autre chose qu'un centième de F1 : la rapidité de prototypage, la visualisation des données et des erreurs, une démarche lisible par des non-programmeurs et des workflows partageables. Je le recommande pour la **formation**, l'**exploration** et les **démonstrations au métier** (analystes, chefs de projet, experts fraude qui veulent tester une idée), ainsi que pour des traitements de données récurrents (KNIME). Pour un modèle critique en production, qui doit être tracé, testé, versionné et servi, le code (scikit-learn ou FLAML avec MLflow et DVC) reste plus adapté.

## Livrables
- `src/automl.py`, les trois exécutions MLflow (`reports/etape2_runs_mlflow.txt`) et `reports/flaml.log`.
- Orange : `workflows/fraude-tp5.ows`, `models/fraude-gb.pkcls`, les tableaux Test and Score avant et après amélioration et la matrice de confusion (`reports/etapes4-6_orange.txt`, `reports/etape6_verification_ows.txt`).
- KNIME : à réaliser sur un poste où KNIME est installé (`tp5-fraude.knwf`, captures des Scorers et du composant AutoML).
- `reports/comparatif.md`.
- Captures d'écran Orange : ouvrir `python -m Orange.canvas workflows/fraude-tp5.ows`.
