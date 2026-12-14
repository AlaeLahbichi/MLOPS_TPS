# Phase B — Réponses (matricule R-2023-000164, G = 164)

## B1 — Le fichier brut sous DVC
`dvc add data/brut/ref-des-medicaments-cnops-2014.xlsx` : Git ne suit plus le XLSX mais le petit fichier
**`ref-des-medicaments-cnops-2014.xlsx.dvc`** (plus `.dvc/config`, `.dvcignore`). Le XLSX lui-même est ignoré par Git
(règle `/data/brut/*.xlsx` du `.gitignore`).
```
outs:
- md5: 68a57c72d5eeb4c5256fba3322393d32
  size: 530243
```
L'empreinte est **identique au MD5 relevé en A2** : DVC identifie le fichier par son contenu.
Preuve : `reports/B1_dvc_add.txt`.

## B2 — Stockage local ../stockage-dvc
`dvc remote add -d stockage ../stockage-dvc` puis `dvc push`. Le dossier contient
`files/md5/68/a57c72d5eeb4c5256fba3322393d32` (puis `files/md5/be/568be0...` après la v2).
Les noms sont illisibles car le stockage est **adressé par contenu** : chaque fichier est rangé sous son empreinte MD5
(2 premiers caractères = sous-dossier). Un même contenu n'est stocké qu'une fois, et l'intégrité est vérifiable.

## B3 — Version 2 et retour à la v1
`python src/creer_v2.py` : **5 709 lignes** en v2 (208 présentations à PPV = 0 retirées sur 5 917).
Étiquettes Git `donnees-v1` et `donnees-v2`.
Retour exact à la v1 :
```
git checkout donnees-v1 -- data/brut/ref-des-medicaments-cnops-2014.xlsx.dvc
dvc checkout data/brut/ref-des-medicaments-cnops-2014.xlsx.dvc
```
Preuve : `md5` du fichier = `68a57c72d5eeb4c5256fba3322393d32` (même valeur qu'en A2 et dans le `.dvc` de la v1)
et 5 917 lignes. Retour à la v2 avec les mêmes commandes et `donnees-v2`. Preuve : `reports/B3_retour_v1.txt`.

## B4 — Graphe `dvc dag` (`reports/B4_dvc_dag.txt`)
`fichier brut .dvc → valider → preparer → entrainer → evaluer`
| Étape | Dépendances | Paramètres | Sorties |
|---|---|---|---|
| valider (B7) | XLSX brut, `src/valider.py` | `validation` | `reports/validation.json` |
| preparer | `reports/validation.json`, XLSX brut, `src/decouper.py`, `src/preparation.py`, `src/config.py` | `etudiant.graine`, `decoupage.taille_test` | `data/prepare/train.csv`, `test.csv` |
| entrainer | `train.csv`, `src/entrainer.py` | `etudiant.graine`, `modele.n_estimators`, `modele.max_depth` | `models/model.pkl` |
| evaluer | `test.csv`, `models/model.pkl`, `src/evaluer.py` | `qualite.seuil_f1` | `reports/metrics.json` (métrique) |

## B5 — Deux fois `dvc repro`
2e exécution : `Stage '...' didn't change, skipping` puis **`Data and pipelines are up to date.`**
DVC compare les empreintes des dépendances, paramètres et sorties avec celles de `dvc.lock` : rien n'a changé, donc rien n'est relancé.
Profondeur 12 → 8 seule : **`entrainer` et `evaluer` sont relancées**, `preparer` est sautée car
`modele.max_depth` ne fait pas partie de ses paramètres et ses dépendances n'ont pas changé.
Preuves : `reports/B5_repro1.txt`, `B5_repro2.txt`, `B5_repro_profondeur.txt`.

## B6 — Expériences DVC (`dvc exp run -S modele.max_depth=…`)
| Expérience | max_depth | F1 | précision | rappel |
|---|---|---|---|---|
| profondeur-8 | 8 | 0,6667 | 0,7642 | 0,5912 |
| profondeur-12 | 12 | 0,7445 | 0,7854 | 0,7077 |
| profondeur-16 | 16 | **0,7783** | 0,7852 | **0,7714** |

Je retiens **16** : meilleur F1 (+0,034), gagné entièrement par le rappel (+6 points) à précision égale,
donc plus de médicaments non remboursés repérés sans plus de fausses alertes. Réserve : le choix est fait sur le jeu de test,
une validation croisée sur l'entraînement serait plus rigoureuse. `params.yaml` reste à 12, profondeur du modèle de référence
imposé par l'énoncé. Preuves : `reports/B6_dvc_exp_show.txt`, `B6_experiences.csv`.

## B7 — Étape de validation (`src/valider.py`)
Règles lues dans `params.yaml` (`validation`) :
1. les 12 colonnes attendues sont présentes ;
2. `PPV`, `PH`, `PRIX_BR` sont numériques et jamais négatifs ;
3. `TAUX_REMBOURSEMENT` ∈ {0 %, 70 %} et `PRINCEPS_GENERIQUE` ∈ {P, G} ;
4. au moins 1 000 lignes et aucun `CODE` en double.

Sur une copie sans `PPV` :
```
DONNEES REFUSEES : copie_sans_PPV.xlsx
  - colonnes manquantes : ['PPV']
code retour : 1
```

## B8 — Pipeline avec une profondeur de 2
`valider` et `preparer` sont sautées ; `entrainer` tourne ; `evaluer` calcule
**F1 = 0,3529** (précision 0,8293, rappel 0,2242), puis s'arrête :
`F1 0.3529 < seuil 0.65 (params.yaml, qualite.seuil_f1) : modele refuse` → `ERROR: failed to reproduce 'evaluer'`.
Le seuil est lu dans **`params.yaml`, clé `qualite.seuil_f1`**, par `src/evaluer.py`. Comme l'étape a échoué,
`dvc.lock` n'enregistre pas `evaluer`, et le pipeline reste « à refaire ». Après retour à 12, `dvc repro` récupère
les sorties depuis le cache sans réentraîner. Preuve : `reports/B8_profondeur2.txt`.
