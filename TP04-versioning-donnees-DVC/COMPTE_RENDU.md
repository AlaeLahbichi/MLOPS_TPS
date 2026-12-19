# Compte rendu — TP 4 : Versionner données et expérimentations avec DVC

Réalisé par : Alae Lahbichi (5IASDR4). Environnement partagé : `../requirements-tp01-05.txt` (DVC 3.67.1). Les sorties brutes de chaque étape sont dans `reports/`.

## Résultats obtenus

**Étape 1 : un gros fichier dans Git** (`reports/etape1_git_gros_fichier.txt`)
```
 32M  data/gros.csv
 13M  .git      (après commit)
 13M  .git      (après annulation du commit et suppression du fichier)
```
La taille du `.git` ne redescend pas. Elle est de 13 Mo au lieu des 35 Mo du sujet, parce que Git compresse ses objets avec zlib et que 400 copies du même CSV se compressent très bien. Avec des données réelles peu redondantes (images, parquet), le dépôt grossirait d'autant.

**Étapes 2 et 3 : deux versions des données**
- v1 : `md5: 6203c87193e8cda3ca48b453c49dbca0`, `size: 80901`, pointeur de **97 octets**, `1 file pushed`, tag `v1`.
- `dvc status` détecte `modified: data/transactions.csv` après la nouvelle collecte (montants × 1.3), puis v2 est enregistrée avec `1 file pushed` et le tag `v2`.

**Étape 4 : retour arrière complet** (`reports/etape4_retour_arriere.txt`)
```
git checkout v1 && dvc checkout   ->  493.42,4,3,0,0
git checkout main && dvc checkout ->  641.45,4,3,0,0      (493.42 × 1.3 = 641.45 ✔)
```
Le code et les données restent cohérents. La première ligne diffère de celle affichée dans le sujet (`339.34`), alors que notre md5 v1 est **identique** au sien : la ligne du sujet est donc illustrative.

**Étape 5 : pipeline `dvc.yaml`.** Les trois étapes tournent, `dvc.lock` est généré et `dvc dag` affiche `transactions.csv.dvc → preparer → entrainer → evaluer` (avec `preparer → evaluer`). F1 = 0.8636.

**Étape 6 : cache et déclenchement ciblé** (`reports/etape6_cache.txt`)
```
dvc repro  ->  Stage 'preparer' / 'entrainer' / 'evaluer' didn't change, skipping
               Data and pipelines are up to date.
max_depth 12 -> 6, dvc repro  ->  Stage 'preparer' didn't change, skipping
                                  Running stage 'entrainer' / Running stage 'evaluer'
dvc metrics show  ->  reports/metrics.json  f1 0.8306  precision 0.9035  recall 0.7687
```
F1 = 0.8306, identique au sujet.

Remarque : sur les données v2, le F1 avec la profondeur 12 reste 0.8636, comme en v1. Une forêt aléatoire découpe sur des seuils, donc multiplier `montant` par 1.3 (une transformation monotone) ne change aucune prédiction.

**Étape 7 : expérimentations** (`reports/etape7_experimentations.txt`)

| Expérimentation | n_estimators | max_depth | f1 | precision | recall |
|---|---|---|---|---|---|
| main (HEAD) | 300 | 6 | 0.8306 | 0.9035 | 0.7687 |
| gawsy-dolt | 300 | 8 | 0.8594 | 0.9016 | 0.8209 |
| tumid-conk | 300 | 16 | 0.8626 | 0.8828 | 0.8433 |
| dirty-chow | 600 | 20 | 0.8636 | 0.8769 | 0.8507 |

`dvc metrics diff HEAD` donne f1 +0.033 et recall +0.082 pour la dernière expérimentation. Le nombre de commits Git est **5 avant et 5 après** : l'historique reste propre.

**Étape 8 : travail en équipe** (`reports/etape8_clone_dvc_pull.txt`)
```
git clone  ->  data/ ne contient que transactions.csv.dvc
dvc pull   ->  A data/prepare/   A data/transactions.csv   A models/model.pkl
               5 files fetched and 4 files added
md5 (clone)   06a6b2728dcfb78f575b97597a72cc9a
md5 (origine) 06a6b2728dcfb78f575b97597a72cc9a   ✔ identiques
```

## Questions

**1. Pourquoi la taille de `.git` ne redescend-elle pas après la suppression du gros fichier ?**
Git est un historique **immuable** et adressé par contenu. Le commit « test: gros fichier » a créé un objet blob contenant le CSV dans `.git/objects`. Revenir à `HEAD~1` ne fait que déplacer la branche : le commit devient inaccessible, mais l'objet reste stocké (et référencé par le reflog) jusqu'à un nettoyage explicite (`git reflog expire` puis `git gc --prune`). S'il a été poussé, il est en plus sur le serveur et dans les clones des collègues : il faudrait réécrire l'historique pour s'en débarrasser.

**2. Que contient le fichier `.dvc`, et où sont réellement les données ?**
Le `.dvc` (97 octets) est un pointeur YAML : `md5` du contenu, `size`, algorithme `hash` et `path` relatif. Les données sont : (1) dans l'espace de travail, `data/transactions.csv`, ignoré par Git ; (2) dans le **cache local** `.dvc/cache/files/md5/62/03c871…`, rangé par empreinte ; (3) dans le **stockage distant** après `dvc push` (ici `stockage-dvc/files/md5/…`, en vrai S3, Azure ou MinIO). Git ne voit que le pointeur.

**3. Un collègue fait `git checkout v1` mais oublie `dvc checkout` : que risque-t-il ?**
Le code, `params.yaml` et le pointeur `.dvc` sont en v1, mais le CSV de l'espace de travail est encore en **v2**. Il entraîne ou évalue alors le code v1 sur les données v2, sans aucune erreur visible : ses résultats ne correspondent à aucune version réelle, et il peut tirer de fausses conclusions ou enregistrer un modèle non reproductible. `dvc status` le signalerait (`modified: data/transactions.csv`). On peut automatiser le `dvc checkout` avec les hooks Git (`dvc install`).

**4. Vous ne modifiez que `max_depth`. Pourquoi l'étape de préparation n'est-elle pas rejouée ?**
DVC compare les empreintes des **dépendances déclarées** de chaque étape avec celles enregistrées dans `dvc.lock`. `preparer` ne dépend que de `src/preparer.py`, `data/transactions.csv` et `preparation.test_size`, et aucune n'a changé : ses sorties en cache restent valides. `entrainer`, lui, déclare `entrainement.max_depth`, donc il est rejoué, et `evaluer` aussi, car sa dépendance `models/model.pkl` a changé d'empreinte.

**5. DVC et MLflow se recouvrent-ils ?**
Un peu (tous deux tracent métriques et paramètres), mais ils répondent à des besoins différents et se complètent :
- **DVC** versionne les **données et les artefacts volumineux** avec Git, décrit le **pipeline** (dépendances, cache, `dvc repro` qui ne rejoue que le nécessaire) et permet de restaurer exactement l'état code + données d'un commit. `dvc exp` compare des essais sans polluer Git.
- **MLflow** **journalise les exécutions** (paramètres, métriques, artefacts, interface de comparaison), gère le **registre de modèles** (versions, alias staging/production, retour arrière) et le **service** du modèle (`mlflow models serve`).

On utilise les deux : DVC garantit qu'on peut **reproduire** un modèle (quelles données, quel code, quelles étapes), et MLflow qu'on peut le **suivre, le promouvoir et le servir**. Le lien se fait en journalisant dans MLflow le commit Git et l'empreinte DVC des données (TP 3).

## Livrables
- Dépôt : `dvc.yaml`, `params.yaml`, `dvc.lock`, `data/transactions.csv.dvc`, `.dvc/config`, et le stockage `stockage-dvc/`.
- Sorties des deux `dvc repro` consécutifs : `reports/etape6_cache.txt`.
- Tableau `dvc exp show` : `reports/etape7_experimentations.txt`.
- Preuve du clone + `dvc pull` avec md5 identiques : `reports/etape8_clone_dvc_pull.txt`.
