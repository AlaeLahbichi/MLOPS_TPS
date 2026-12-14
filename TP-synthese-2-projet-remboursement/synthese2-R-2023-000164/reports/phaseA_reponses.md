# Phase A — Réponses (matricule R-2023-000164, G = 164)

## A1 — .venv/ et mlruns/ jamais commités
Commande : `git check-ignore -v .venv/ mlruns/`
```
.gitignore:2:.venv/	.venv/
.gitignore:4:mlruns/	mlruns/
```
Pour chaque chemin, Git affiche le fichier, la ligne et la règle qui l'exclut. Un chemin qui ne serait pas ignoré
n'apparaîtrait pas (code retour 1). `git status --short --ignored` les classe en `!!` (ignorés).

## A2 — Fichier et fiche du portail
| Élément | Valeur |
|---|---|
| Taille | 530 243 octets (identique à la taille déclarée par le portail) |
| Empreinte MD5 | `68a57c72d5eeb4c5256fba3322393d32` |
| Licence | Open Data Commons Open Database License (ODbL) |
| Mise à jour | ressource déposée le 18/12/2017 ; fiche modifiée le 13/12/2021 |

## A3 — Volume et cible
5 917 lignes, 12 colonnes ; 1 977 présentations non remboursées, soit **33,41 %**.

## A4 — DOSAGE1
- 181 valeurs vides ;
- 946 valeurs non convertibles en nombre (vides compris), soit 765 non vides ;
- exemples : `1 / 125`, `500 / 62.5`, `100 / 12.5` (761 cas) : ce sont des **associations de deux molécules**
  (dosage de la 1re / de la 2e, ex. amoxicilline 500 mg / acide clavulanique 62,5 mg) ; `0,25` et `0,5` (4 cas) :
  des décimaux écrits avec une **virgule** ;
- en les remplaçant par 0 on perd l'information de dosage, et on mélange « vide », « association » et
  « vraiment 0 » dans une même valeur. Ce 0 devient un indicateur caché d'association : 56,24 % de non
  remboursés quand le dosage vaut 0, contre 29,07 % sinon.

## A5 — DCI la plus fréquente
**AMOXICILLINE, 157 présentations.** `nb_meme_dci` mesure la concurrence sur une molécule : plus une DCI a de
présentations (génériques nombreux, molécule ancienne et courante), plus elle est remboursée :
| nb_meme_dci | taux non remboursé | présentations |
|---|---|---|
| 1 | 70,59 % | 408 |
| 2-5 | 53,51 % | 1 398 |
| 6-20 | 35,96 % | 1 955 |
| > 20 | 11,04 % | 2 156 |

## A6 — Découpage (graine 164)
4 437 lignes d'entraînement, 1 480 de test ; taux de classe 1 : global 33,41 %, train 33,40 %, test 33,45 %.
Les taux sont presque identiques parce que le découpage est **stratifié** sur la cible
(`stratify=y`) : chaque partie garde la proportion de classe 1. Il ne peut pas être exactement égal
car 1 977 × 0,25 n'est pas un entier.
