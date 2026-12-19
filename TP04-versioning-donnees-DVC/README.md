# TP 4 — Versionner données et expérimentations avec DVC

Versioning des données avec DVC, stockage distant, retour arrière code + données, pipeline `dvc.yaml` avec cache, comparaison d'expérimentations (`dvc exp`), clone d'un collègue suivi d'un `dvc pull`.

## Environnement (partagé TP 1 à 5)

```bash
source ../.venv/bin/activate        # dvc[all] est dans ../requirements-tp01-05.txt
```

## Ce dossier est un projet DVC autonome

- `.dvc/config` : le stockage distant par défaut `local` pointe vers [`stockage-dvc/`](stockage-dvc), dans ce dossier. Il est versionné avec le TP pour que `dvc pull` fonctionne juste après un clone. Dans un vrai projet, ce serait un bucket S3, Azure Blob ou MinIO ; seule la ligne `url` change.
- `data/transactions.csv.dvc` : le pointeur vers la **version 2** des données (montants × 1.3, md5 `06a6b272…`). Le CSV lui-même est ignoré par Git (`data/.gitignore`).
- `dvc.yaml` et `dvc.lock` : le pipeline `preparer → entrainer → evaluer`, et l'état exact (empreintes) de sa dernière exécution.
- `params.yaml` : réglages du pipeline (300 arbres, profondeur 12).
- `reports/metrics.json` : métriques suivies par Git (`cache: false`).

```bash
cd TP04-versioning-donnees-DVC
dvc pull          # recupere data/transactions.csv, data/prepare/ et models/model.pkl
dvc repro         # "Data and pipelines are up to date." : rien a rejouer
dvc exp run -S entrainement.max_depth=8   # nouvelle experimentation
```

## Comment le TP a été exécuté

Le sujet s'appuie sur l'historique Git du projet (tags v1, v2, v3, `git checkout v1`, annulation d'un commit). Un dépôt imbriqué dans ce dépôt n'étant pas possible, j'ai joué le TP dans un dépôt de travail dédié (`tp-mlops`), puis copié ici l'état final. Les sorties de chaque étape sont dans `reports/`, et `reports/historique_git.txt` donne l'historique et les tags de ce dépôt de travail :

```
1822df3 (tag: v3) pipeline DVC complet
0c975a3 pipeline DVC (max_depth 6)
77ed25d (tag: v2) data: jeu de donnees v2
1735179 (tag: v1) data: jeu de donnees v1
a64152b chore: initialisation DVC
bb4f5da code du pipeline (TP 2)
```
