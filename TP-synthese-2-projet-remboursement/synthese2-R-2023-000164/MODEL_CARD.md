# Fiche du modèle — `remboursement-rf` (alias `production`, version 1)

Étudiant : LAHBICHI Alae — matricule R-2023-000164 — graine G = 164

## Usage prévu
- **But** : repérer, à partir des seules caractéristiques d'une présentation de médicament, celles qui risquent de
  ne **pas être remboursées** (classe 1), pour aider le gestionnaire à **prioriser** les dossiers à examiner.
- **Utilisateurs** : gestionnaires de la CNOPS. Le modèle **propose un ordre d'examen** ; il ne décide pas.
- **Hors périmètre** : décision automatique de remboursement, conseil médical, fixation des prix.

## Données
- Référentiel des médicaments CNOPS 2014, portail data.gov.ma, licence ODbL ; fichier XLSX suivi par DVC.
- Version 1 (étiquette Git `donnees-v1`) : 5 917 présentations, 1 977 non remboursées (33,41 %).
- Découpage : 25 % de test, stratifié sur la cible, graine 164 (4 437 / 1 480 lignes).
- Cible : `non_rembourse` = 1 si `TAUX_REMBOURSEMENT` vaut « 0% ». Le taux ne sert qu'à construire la cible.

## Modèle
- Forêt aléatoire scikit-learn 1.9.1 : 200 arbres, profondeur maximale 12, `random_state` = 164.
- 9 variables, dans cet ordre : `ppv, ph, prix_br, ecart_br, dosage, generique, nb_meme_dci, injectable, comprime`
  (préparation unique : `src/preparation.py`).
- Signature MLflow : 9 entrées (5 `double`, 4 `long`), sortie : classe prédite (`long`).

## Performances (jeu de test, classe 1)
| Métrique | Valeur |
|---|---|
| F1 | 0,7434 |
| Règle de qualité | F1 ≥ 0,65 (`params.yaml`, `qualite.seuil_f1`) : respectée |
| Variables les plus utiles (permutation, F1) | `nb_meme_dci` 0,226 ; `dosage` 0,143 ; `generique` 0,059 |

## Explications
- Globales : importance par permutation et MDI (`F1_importances.png`), PDP/ICE (`F2_pdp_ice.png`).
- Locales : SHAP (`F4_shap_waterfall.png`), LIME (5 graines), contrefactuels.
- Exemple : STRATTERA 18 MG (CODE 6118001071074) : probabilité 0,6669 ; base 0,3346 ;
  `nb_meme_dci` = 10 (+0,142), princeps (+0,095), `ph` élevé (+0,050).

## Limites et risques
- **Équité** : le modèle signale beaucoup plus les **princeps** (44,5 % de prédictions 1, 19,0 % de fausses alertes)
  que les génériques (15,8 % ; 3,0 %). Retirer `generique` réduit l'écart (21,3 et 10,1 points) sans le supprimer,
  car d'autres variables (prix, nombre de présentations de la DCI) portent la même information.
  Les laboratoires de princeps et leurs patients supportent l'essentiel des fausses alertes.
- **Fuite possible** : `PRIX_BR` (et `ecart_br`) est fixé pendant la procédure de remboursement ; il n'est pas
  toujours connu pour un médicament nouveau. Sans ces deux variables, le F1 baisse peu (0,7339).
- **Médicament nouveau** : `nb_meme_dci` se calcule sur le référentiel ; une DCI inconnue compte 1.
- **Données de 2014** : les règles de remboursement et les prix ont pu changer depuis ; réentraînement mensuel prévu
  (flux Prefect `reentrainement-medicaments`).
- Les explications SHAP et LIME ne concordent pas toujours (LIME met `ecart_br = 0` en tête) : l'explication
  destinée au gestionnaire s'appuie sur les contributions stables.

## Suivi
- Expérience MLflow `medicaments-R-2023-000164` ; registre `remboursement-rf` (production = version 1 après retour arrière).
- Contrôles automatiques avant enregistrement : qualité (F1 ≥ 0,65) et explicabilité (aucune variable ne porte plus
  de 50 % de l'importance par permutation).
