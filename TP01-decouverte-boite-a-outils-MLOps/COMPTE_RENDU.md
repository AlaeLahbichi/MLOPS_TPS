# Compte rendu — TP 1 : Découvrir la boîte à outils MLOps

Réalisé par : Alae Lahbichi (5IASDR4)

Environnement : Python 3.12, MLflow 3.18.2, DVC 3.67.1, scikit-learn 1.9.1 (`.venv` partagé, voir `../requirements-tp01-05.txt`).

## Résultats obtenus

| Étape | Résultat obtenu | Attendu par le sujet |
|---|---|---|
| 1. Données | 5 000 lignes, 568 fraudes | identique |
| 3. Premier run `rf-200-8` | F1 = 0.8549 | identique |
| 4. Série de 5 runs | 0.6634 / 0.8549 / 0.8636 / **0.8669** / 0.8636 | 0.6634 / 0.8549 / 0.8636 / 0.8669 / 0.8631 |
| 5. Registre | `rf-500-16` (F1 0.8669) → `fraude-tp1` v1, alias `@production` | identique |
| 6. Rechargement par alias | `prediction : [1]` | identique |
| 7. DVC | md5 `6203c87193e8cda3ca48b453c49dbca0`, 80 901 octets, pointeur de 97 octets | identique |
| 8. `run_tp1.sh` | rejoue les 5 runs d'affilée | identique |

Seul écart : `rf-600-24` donne 0.8636 au lieu de 0.8631, sans doute à cause de la version de scikit-learn (1.9.1). Comme le dit le sujet, le gain plafonne après 300 arbres : de 300 à 600 arbres, le F1 ne bouge que de quelques millièmes.

Problème rencontré à l'étape 6 : avec MLflow 3.18, la signature déduite par `autolog` déclare `montant` en `double`. Envoyer `8500` (un entier) déclenche `Incompatible input types for column montant. Can not safely convert int64 to float64`. Il faut envoyer `8500.0` : c'est corrigé dans `src/recharger.py`.

Les sorties brutes sont dans `reports/` (`etape1_…` à `etape8_…`).

## Questions

**1. Paramètre ou métrique ?**
Un paramètre est une entrée fixée avant l'entraînement, qui décrit la configuration de l'exécution. Il est enregistré une seule fois. Exemple : `n_estimators = 500`. Une métrique est une sortie mesurée sur le résultat. Elle est numérique, sert à comparer les exécutions et peut être journalisée plusieurs fois (par exemple à chaque époque). Exemple : `f1_test = 0.8669`.

**2. Deux F1 très proches, deux durées très différentes : lequel promouvoir ?**
Le plus rapide. Un écart de quelques millièmes de F1 n'est pas significatif sur 1 250 lignes de test : il tient dans le bruit du découpage. En revanche, la durée se répercute sur le coût d'entraînement, la latence d'inférence, la taille du modèle et la consommation en production. Dans notre série, `rf-300-12` (0.8636) se défend face à `rf-500-16` (0.8669) avec 40 % d'arbres en moins. À performance équivalente, on prend le modèle le plus simple et le moins cher.

**3. Pourquoi l'alias `production` plutôt que le numéro de version ?**
L'alias sépare le code du service de la version servie. Le service charge toujours `models:/fraude-tp1@production`. Promouvoir une nouvelle version, ou revenir en arrière, revient à déplacer l'alias dans le registre, sans modifier le code, sans le reconstruire et sans le redéployer. Avec un numéro de version écrit en dur, chaque mise à jour du modèle exigerait une livraison de code.

**4. Que contient le fichier `.dvc`, et pourquoi Git ne doit pas suivre le CSV ?**
Le fichier contient l'empreinte md5 du contenu (`6203c871…`), sa taille (80 901 octets), l'algorithme de hachage et le chemin relatif (`transactions.csv`). Il pèse 97 octets. Git est conçu pour du texte qui change peu à la fois. Il conserve chaque version d'un fichier pour toujours, ce qui fait grossir le dépôt sans retour possible et ralentit chaque clone. Les données volumineuses vont donc dans le cache et le stockage distant de DVC, et Git ne versionne que le pointeur. Ce pointeur suffit à retrouver exactement le bon contenu.

**5. Deux informations à journaliser en plus pour une exécution vraiment reproductible**
- La version du code : le hash du commit Git, ainsi que l'état « modifié ou non » du répertoire de travail.
- La version exacte des données : l'empreinte DVC ou md5 de `transactions.csv`.

On pourrait aussi ajouter l'environnement (versions de Python, scikit-learn et MLflow, via `requirements.txt`) et toutes les graines aléatoires, y compris celle du découpage (`random_state=42`).

## Livrables

- Scripts : `donnees.py`, `src/train.py`, `src/enregistrer.py`, `src/recharger.py`, `run_tp1.sh` (fonctionnel).
- Pointeur DVC : `data/transactions.csv.dvc`.
- Captures MLflow (comparaison des 5 runs, onglet Models avec `@production`) : à prendre dans l'interface `http://127.0.0.1:5000` après `./run_tp1.sh` et `python src/enregistrer.py`. Le tableau de comparaison est aussi disponible en texte dans `reports/etape4_comparaison_runs.txt`.
