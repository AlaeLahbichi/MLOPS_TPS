# TP de synthèse MLOps — Projet « Médicaments »

**Binôme :** _NOM 1_, _NOM 2_ · **Groupe :** _…_ · **Date :** 19/10/2026
**Système :** macOS (Darwin 27) · **Python** 3.12.11 · **MLflow** 3.17.1 · **scikit-learn** 1.9.1 · **pandas** 3.0.6 · openpyxl 3.1.5 · skops 0.16.0

---

## 1. Les données

| Élément | Valeur |
|---|---|
| Source | data.gov.ma, jeu « Référentiel des médicaments », producteur CNOPS |
| Ressource | `ref-des-medicaments-cnops-2014.xlsx` (ressource créée le 18/12/2017) |
| Licence | Open Data Commons Open Database License (ODbL) |
| Dernière mise à jour de la fiche | 13/12/2021 |
| Taille / MD5 | 530 243 octets / `68a57c72d5eeb4c5256fba3322393d32` (conformes) |

Remarque : le fichier fourni au départ avec le sujet avait une autre taille (480 176 octets) et une autre empreinte. Nous avons retéléchargé la ressource officielle depuis le portail ; c'est elle qui est dans `data/brut/`.

**Résultats de l'exploration** (`python src/explorer.py`) : 5 917 lignes × 12 colonnes ; 3 031 princeps / 2 886 génériques ; valeurs manquantes : 181 dans DOSAGE1, 171 dans UNITE_DOSAGE1, aucune ailleurs ; taux : 3 940 à 70 %, 1 977 à 0 % ; PPV médian 65,40 DH, max 38 480 DH ; 1 134 molécules. Tous les points de contrôle sont atteints.
Autres constats : 208 PPV nuls, 421 PH nuls, 761 dosages non numériques (« 600 / 5 »), 703 lignes en double hors code-barres.

> [CAPTURE A1 : `ls -l data/brut && md5 data/brut/*.xlsx` + versions]
> [CAPTURE A2 : `python src/explorer.py` et sa sortie complète]

### Choix de préparation (fonction unique `preparer()` dans `src/donnees.py`)

| Problème | Traitement | Justification |
|---|---|---|
| Taux en texte (« 70% ») | retrait du `%`, `to_numeric`, ÷ 100 → 0,7 / 0 | variable numérique ordonnée |
| Dosage non numérique (« 600 / 5 ») | premier nombre avant le `/` (`to_numeric(errors="coerce")`) | garde la quantité de principe actif |
| Dosage manquant / illisible | remplacé par 0 + variable `DOSAGE_MANQUANT` (0/1) | ne pas perdre de lignes, et laisser le modèle savoir que la valeur était absente |
| Prix nuls | divisions protégées : ratio = 0 (ou 1) si le dénominateur est nul | évite l'infini et les NaN |
| Types | toutes les variables converties en `float64` | la signature MLflow est stricte (double) |

**Les 11 variables** : 5 d'origine (PPV, PH, PRIX_BR, TAUX_REMB, DOSAGE) et 6 construites :
DOSAGE_MANQUANT, LOG_PPV, RATIO_PH_PPV, et trois variables **par molécule** (`groupby` + `transform`) :
NB_PRESENTATIONS_DCI (nombre de présentations de la même DCI), NB_NOMS_DCI (nombre de noms commerciaux distincts), PRIX_RELATIF_DCI (PPV / PPV médian de la molécule). Aucune n'utilise la cible.

---

## 2. Phase A — voir section 1.

## 3. Phase B — Comparaison des algorithmes

Commandes : `mlflow server --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlartifacts --host 127.0.0.1 --port 5000` puis `python src/comparer.py`.

Un run par algorithme dans `medicaments-exploration`, avec paramètres (algorithme, famille, nb_variables, hyperparamètres), métriques (f1, precision, rappel, duree_entrainement_s) et tags `dataset` / `source`.

Mise à l'échelle : régression logistique, k-NN, SVM et MLP reposent sur des distances ou des gradients, donc sont sensibles à l'échelle → `make_pipeline(StandardScaler(), modèle)`. Le scaler est appris dans le `fit` sur l'entraînement uniquement : aucune fuite du test. Arbres, boosting et bayésien naïf gaussien n'en ont pas besoin.

| Run | Famille | F1 | Précision | Rappel | Durée (s) |
|---|---|---|---|---|---|
| regression-logistique | linéaire | 0,6652 | 0,7011 | 0,6328 | 0,029 |
| knn-k5 | plus proches voisins | 0,7297 | 0,6995 | 0,7627 | 0,004 |
| arbre-decision-p8 | arbre seul | 0,7416 | 0,6937 | 0,7966 | 0,013 |
| **gradient-boosting** | boosting | **0,7973** | **0,7690** | **0,8277** | 2,650 |
| hist-gradient-boosting | boosting | 0,7905 | 0,7625 | 0,8206 | 0,785 |
| svm-rbf | SVM | 0,7390 | 0,7230 | 0,7556 | 0,206 |
| bayes-naif-gaussien | bayésien naïf | 0,6566 | 0,4929 | 0,9831 | 0,001 |
| mlp-100 | réseau de neurones | 0,7480 | 0,7050 | 0,7966 | 1,633 |

**Choix : GradientBoostingClassifier (300 arbres, profondeur 5, learning rate 0,05).** Meilleur F1 (0,797), meilleure précision et meilleur rappel à la fois. HistGradientBoosting est proche (0,791) et 3× plus rapide ; l'écart de 2,6 s d'entraînement est négligeable ici. Seuls les deux boostings dépassent le seuil de 0,75. Le bayésien naïf a un rappel de 0,98 mais une précision de 0,49 : il prédit presque toujours « générique ».

> [CAPTURE B1 : commande du serveur] [CAPTURE B2 : sortie de comparer.py]
> [CAPTURE B3 : tableau des runs dans l'UI avec colonnes f1/precision/rappel] [CAPTURE B4 : vue Chart / Compare]

---

## 4. Phase C — Pipeline reproductible

- `src/preparer.py` : XLSX → `data/prepare/train.csv` (4 437 lignes) et `test.csv` (1 480 lignes).
- `src/entrainer.py` : `train.csv` → `models/modele.skops`.
- `src/evaluer.py` : modèle + `test.csv` → `reports/metrics.json` et `reports/matrice_confusion.png`.
- `params.yaml` : découpage, algorithme, hyperparamètres de 4 réglages, **seuil 0,75**, chemins.
- `pipeline.py` : run parent dans `medicaments-pipeline`, un run enfant (`nested=True`) par étape, puis paramètres, métriques et matrice de confusion sur le parent. Si F1 < seuil : tag `validation=refuse` + `motif_refus`, run terminé en `FAILED`, rien au registre, `sys.exit(1)`. Sinon : tag `validation=accepte`, modèle journalisé avec signature et enregistré dans `medicament-generique`.

| Exécution | F1 | Résultat | Code de sortie |
|---|---|---|---|
| `python pipeline.py --algo regression_logistique` | 0,6652 | REFUSÉ, run FAILED, tag `validation=refuse` | **1** |
| `python pipeline.py` (gradient_boosting) | 0,7973 | ACCEPTÉ → version 1 | 0 |
| `mlflow run . -P algo=gradient_boosting_simple --env-manager local --experiment-name medicaments-pipeline` | 0,7687 | ACCEPTÉ → version 2, « Run … succeeded » | 0 |

Le paramètre `algo` déclaré dans `MLproject` permet de choisir le réglage avec `-P` (défi bonus). `--env-manager local` réutilise l'environnement courant au lieu d'en créer un nouveau.

Matrice de confusion du meilleur modèle (test, 1 480 lignes) : 596 princeps bien classés, 176 princeps pris pour des génériques, 122 génériques manqués, 586 génériques trouvés.

> [CAPTURE C1 : pipeline accepté] [CAPTURE C2 : pipeline refusé + `echo $?` → 1]
> [CAPTURE C3 : `mlflow run` → succeeded] [CAPTURE C4 : runs imbriqués dépliés, refus en échec]
> [CAPTURE C5 : page du run parent : params, métriques, tags] [CAPTURE C6 : artefact `evaluation/matrice_confusion.png`]

---

## 5. Phase D — Signature, registre, alias, service

**Signature** (fichier `MLmodel`) : 11 entrées, toutes `double`, sortie `GENERIQUE` de type `long`. Elle est inférée par `infer_signature` sur 5 lignes d'entraînement converties en `float64`, et un `input_example` est joint. Le dossier du modèle contient `MLmodel`, `model.skops`, `input_example.json`, `serving_input_example.json`, `conda.yaml`, `python_env.yaml`, `requirements.txt`.

**Registre** (`python src/registre.py`) :

| Version | Réglage | F1 | Alias |
|---|---|---|---|
| 1 | gradient boosting 300 arbres, profondeur 5 | 0,7973 | production (avec description) |
| 2 | gradient boosting 100 arbres, profondeur 3 | 0,7687 | staging |

Le script place les alias, puis charge `models:/medicament-generique@production` et prédit pour DOLIPRANE VITAMINE C (princeps) → 0. Promotion : `production` passe sur v2 → c'est la version 2 qui répond. Retour arrière : `production` revient sur v1 → la version 1 répond. La fonction `predire()` n'a pas changé d'une ligne : seul l'alias côté registre a bougé.

**Service** : `mlflow models serve -m "models:/medicament-generique@production" -p 8000 --host 127.0.0.1 --env-manager local`.

- Requête valide (ZADRYL, cétirizine, générique ; VIVALAN, viloxazine, princeps), format `dataframe_split` → `HTTP 200 {"predictions": [1, 0]}`.
- Requête invalide (3 colonnes seulement et `"dix-neuf"` au lieu d'un nombre) → `HTTP 400 BAD_REQUEST : Data is not compatible with model signature. Failed to convert column PH to type 'float64'`. Le serveur confronte la requête à la signature avant d'appeler le modèle : les données mal formées n'atteignent jamais `predict`.

> [CAPTURE D1 : dossier du modèle + signature] [CAPTURE D2 : sortie de registre.py]
> [CAPTURE D3 : page du modèle au registre, alias visibles] [CAPTURE D4 : requête valide] [CAPTURE D5 : requête invalide]

---

## 6. Synthèse des algorithmes et choix

Voir le tableau de la phase B. Choix retenu par les chiffres : gradient boosting (F1 0,797). Le seuil de 0,75 n'est atteint que par les méthodes de boosting ; la régression logistique (0,665) sert de modèle faible pour démontrer le refus.

## 7. Difficultés rencontrées

| Erreur / symptôme | Cause | Correction |
|---|---|---|
| MD5 du fichier fourni ≠ `68a57c72…` (480 176 octets) | fichier ré-enregistré, pas la ressource d'origine | retéléchargement depuis data.gov.ma : taille et MD5 conformes |
| pandas ne lit pas le XLSX sans moteur (anticipé) | `read_excel` a besoin d'`openpyxl` | `openpyxl` ajouté à `requirements.txt`, `engine="openpyxl"` |
| `UntrustedTypesFoundException` : `sklearn.tree._tree.Tree` | MLflow ≥ 3.16 sauvegarde au format skops, qui refuse les types non approuvés | liste explicite `TYPES_APPROUVES` passée à `skops_trusted_types` (log_model) et à `skops.io.load(trusted=…)` |
| Signature : sortie `tensor int64` au lieu de `long` | `infer_signature` reçoit un tableau numpy | la prédiction est passée en `pd.Series` nommée `GENERIQUE` → colonne `long` |
| `mlflow models serve` : `uvicorn … returned non zero return code` | le venv n'était pas activé, le `uvicorn` du Python système était utilisé | `source .venv/bin/activate` avant de lancer le service |
| `mlflow run` / `models serve` doivent connaître le serveur (anticipé) | ils ne lisent pas `params.yaml` | `export MLFLOW_TRACKING_URI=http://127.0.0.1:5000`, prioritaire aussi dans `config.py` |
| `TypeError: expected str instance, float found` (bonus) | pandas 3 : `astype(str)` conserve les NaN | `fillna("")` avant la concaténation |
| Code de sortie affiché 0 au lieu de 1 | `echo $?` après un pipe renvoie le code de `grep` | lire `$?` sans pipe |

## 8. Questions de réflexion

**1. Pourquoi la régression logistique échoue alors que les arbres réussissent ?**
Les variables sont très asymétriques (PPV de 0 à 38 480 DH, NB_PRESENTATIONS_DCI de 1 à 157) et leur lien avec la cible n'est pas monotone ni additif : un générique est « une présentation bon marché *parmi* une molécule très copiée ». La régression logistique trace une seule frontière linéaire dans l'espace des variables (même après standardisation) et ne capte ni les seuils ni les interactions (prix relatif × nombre de laboratoires). Les arbres découpent par seuils, insensibles à l'échelle et aux valeurs extrêmes, et combinent les variables naturellement ; le boosting corrige ensuite pas à pas les erreurs.

**2. La meilleure variable construite est-elle disponible pour un médicament entièrement nouveau ?**
Non, pas pleinement. NB_PRESENTATIONS_DCI, NB_NOMS_DCI et PRIX_RELATIF_DCI sont calculées sur tout le référentiel : pour une molécule nouvelle, il n'y a qu'une ligne (la sienne), donc ces variables valent 1 / 1 / 1. En production, il faut (a) recalculer ces statistiques à partir du référentiel courant au moment de la prédiction, et non les figer, (b) accepter que le modèle soit moins fiable pour les molécules jamais vues. Le bonus GroupShuffleSplit le mesure : le F1 tombe de 0,797 à 0,672 quand les molécules du test sont inconnues.

**3. Lignes presque identiques et découpage aléatoire.**
Avec un découpage aléatoire, un quasi-doublon peut se retrouver dans l'entraînement et son jumeau dans le test : le modèle « reconnaît » la ligne au lieu de généraliser, et le F1 est optimiste. Mesure : 17,0 % des lignes de test ont un quasi-doublon (même nom, DCI, dosage, forme, présentation, prix) dans l'entraînement, et 90,6 % ont leur molécule déjà vue. Un découpage par groupe (GroupShuffleSplit sur la DCI) fait chuter le F1 de 0,07 à 0,13 selon le modèle.

**4. Si le pipeline refusé s'était terminé avec le code 0 ?**
Une chaîne automatisée (CI/CD, Airflow, `&&` dans un script) aurait considéré l'étape comme réussie et lancé la suite : déploiement, promotion, notification « OK ». Un modèle sous le seuil pourrait être mis en service, ou au minimum l'échec passerait inaperçu. Le code de sortie non nul est le seul signal que lit l'orchestrateur.

**5. Lors du retour arrière, qu'est-ce qui a changé ?**
Côté serveur (registre MLflow) : uniquement le pointeur de l'alias `production`, qui est revenu de la version 2 à la version 1. Les versions, artefacts et runs n'ont pas bougé. Côté application : rien, l'URI `models:/medicament-generique@production` et le code de chargement sont identiques. Un service déjà lancé garde toutefois le modèle chargé en mémoire : il faut le redémarrer (ou recharger) pour qu'il serve la version visée.

**6. Données de 2014 : pourquoi le modèle se dégraderait aujourd'hui ?**
(a) Les prix ont évolué (révisions tarifaires et baisses de prix des médicaments au Maroc, inflation) : les seuils appris sur PPV et PH ne sont plus valables. (b) De nombreux brevets ont expiré depuis : des molécules qui n'avaient qu'un princeps ont maintenant des génériques, ce qui change NB_PRESENTATIONS_DCI et la répartition des classes ; de nouvelles molécules sont arrivées. Détection : comparer la distribution des variables du référentiel actuel avec celle de 2014 (test de Kolmogorov-Smirnov, PSI), suivre la part de génériques prédite, et réévaluer le F1 sur un échantillon récent étiqueté (la colonne P/G est publiée), avec une alerte sous 0,75.

## 9. Défis bonus

**Apport des variables par molécule** (`python src/comparer.py --sans-variable-groupe`) :

| Algorithme | F1 sans | F1 avec | Gain |
|---|---|---|---|
| régression logistique | 0,6302 | 0,6652 | +0,035 |
| k-NN | 0,6528 | 0,7297 | +0,077 |
| arbre de décision | 0,6493 | 0,7416 | +0,092 |
| gradient boosting | 0,7089 | 0,7973 | +0,088 |
| hist gradient boosting | 0,6900 | 0,7905 | +0,101 |
| SVM | 0,6480 | 0,7390 | +0,091 |
| bayésien naïf | 0,6563 | 0,6566 | +0,000 |
| MLP | 0,6586 | 0,7480 | +0,089 |

Sans ces variables, aucun modèle n'atteint le seuil (max 0,709), ce qui confirme le point de contrôle de la phase B.

**Découpage par molécule** (`python src/bonus_groupes.py`) : gradient boosting 0,797 → 0,672 ; réglage simple 0,769 → 0,691 ; régression logistique 0,665 → 0,601 ; arbre 0,742 → 0,617. Le modèle profond perd le plus : il exploitait davantage la mémoire des molécules vues. Le F1 « honnête » pour une molécule nouvelle est sous le seuil.

**Variable texte** (`python src/comparer.py --avec-texte`, FORME contient « COMPRIME ») : effet nul voire légèrement négatif (gradient boosting 0,7973 → 0,7926). La forme galénique n'aide pas à distinguer princeps et générique.

**Paramètres MLproject** : `mlflow run . -P algo=…` (utilisé pour créer la version 2).

## Annexe

Code complet : dossier `projet-medicaments/` (voir `README.md`). Sorties brutes de toutes les commandes : `reports/sorties/`.
