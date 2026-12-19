# Compte rendu — TP 2 : Mettre en œuvre un pipeline MLOps simple

Réalisé par : Alae Lahbichi (5IASDR4). Environnement partagé : `../requirements-tp01-05.txt` (MLflow 3.18.2, scikit-learn 1.9.1).

Schéma du pipeline : voir [README.md](README.md#schéma-du-pipeline).

## Résultats obtenus (sorties brutes dans `reports/`)

| Étape | Obtenu |
|---|---|
| Préparation | 3 750 lignes de train / 1 250 lignes de test |
| Évaluation | F1 0.8636, précision 0.8769, rappel 0.8507 (identique au sujet) |
| Pipeline (exécution parente et 3 enfants) | accepté, `fraude-tp2` v1 enregistré |
| Garde-fou (`max_depth: 2`) | `modele refuse : F1 0.2013 < seuil 0.82`, code de sortie 1, tag `statut=refuse`, aucune version créée |
| `mlflow run .` | `fraude-tp2` v2, `Run … succeeded` |

Adaptations : `sys.executable` à la place de `'python'` dans `subprocess`, et `sed -i ''` sous macOS.

## Défis

### Défi 1 : le meilleur modèle sous contraintes
Modèle de base mesuré sur ce poste : **8.15 Mo, 19.0 ms**, d'où une latence maximale de 6.3 ms (`params.yaml > defi`).

| Tentative (`pipeline_defi.py binome-alae`) | F1 | Taille | Latence | Contraintes |
|---|---|---|---|---|
| RF 300/12 (base) | 0.8636 | 8.15 Mo | 17.8 ms | non |
| RF 60/14 (exemple du sujet) | 0.8615 | 1.65 Mo | 5.0 ms | OK |
| RF 40/16 | 0.8692 | 1.11 Mo | 3.0 ms | OK |
| **LogReg sur log10(montant), seuil choisi par CV : soumis** | 0.8623 | 0.004 Mo | 0.9 ms | OK |

Analyse : l'indice du sujet renvoie à la règle de génération, `score = 2.2·log10(montant) − anciennete/60 + (freq−3)/3 + 1.2·nuit`. Cette règle est **linéaire en log10(montant)**. Une régression logistique sur cette variable transformée (dans un `Pipeline`, donc appliquée aussi par `mesurer.py`) reproduit la forme du vrai modèle. Elle est 2 000 fois plus légère et 20 fois plus rapide que la base, et son seuil est choisi par validation croisée sur le train uniquement. La RF 40/16 obtient un meilleur F1 sur le test visible, mais je l'ai retenue en regardant ce test : sur le jeu caché, la logistique a plus de chances de mieux généraliser. Toutes les tentatives sont tracées dans l'expérience MLflow `defi-tp2`.

### Défi 2 : le seuil qui coûte le moins cher
```
seuil 0.50 : (20800, 20, 16)
meilleur seuil : 0.06 -> cout 7650 MAD | 2 fraudes manquees | 113 fausses alertes
economie : 13150 MAD (63%) par rapport au seuil 0.50
```
Analyse : une fraude manquée coûte 20 fois plus qu'une fausse alerte, donc le seuil optimal descend très bas (0.06). On passe de 20 à 2 fraudes manquées et l'on économise 13 150 MAD sur 1 250 transactions. **Le prix de cette économie** : l'équipe qui traite les alertes passe de 16 à 113 fausses alertes, 7 fois plus. Ce n'est rentable que si une vérification coûte vraiment environ 50 MAD et que l'équipe peut absorber ce volume.

### Défi 3 : le pipeline qui refuse les mauvaises données
Contrôles ajoutés : colonnes attendues, valeurs manquantes, `montant > 0`, `nuit ∈ {0,1}`, `freq_24h ≥ 1`, `anciennete ≥ 0`, `fraude ∈ {0,1}`, taux de fraude entre 1 % et 50 %. L'étape `valider` est placée en tête de `pipeline.py`.
```
validation OK : 5000 lignes, taux de fraude 11.4%
VALIDATION ECHOUEE
 - valeurs manquantes : 25
 - montants <= 0 : 40 lignes
 - nuit doit valoir 0 ou 1
code de sortie : 1
```
Analyse : la validation s'exécute avant la préparation. Un fichier corrompu arrête donc le pipeline (code 1, `check=True`) avant de consommer du calcul ou d'enregistrer un modèle appris sur des données fausses.

### Défi 4 : la reproductibilité croisée
J'ai simulé un clone frais dans un dossier vierge, puis lancé `mlflow run .` : les métriques sont **identiques au chiffre près** (F1 0.8636). Voici ce qui a bloqué au premier essai (le détail est dans `reports/defi4_reproductibilite.txt`) :
- les dossiers vides `models/` et `reports/` ne sont pas versionnés par Git, et `entrainer.py` plantait. Corrigé avec `os.makedirs` ;
- `'python'` dans `subprocess` pouvait pointer vers un autre interpréteur. Remplacé par `sys.executable` ;
- les versions de bibliothèques n'étaient pas figées. Elles sont désormais épinglées dans `requirements-tp01-05.txt` ;
- des commandes propres à Linux (`sed -i`, boucle zsh).

## Questions

**1. Pourquoi l'entraînement ne doit-il jamais refaire le découpage ?**
Le découpage doit être fait une seule fois et figé dans `data/prepare/`. Si chaque étape le refaisait, rien ne garantirait que l'évaluation porte sur des lignes jamais vues à l'entraînement : un changement de graine, de paramètre ou de version de bibliothèque suffirait à faire fuiter des lignes du test dans le train. Les comparaisons entre exécutions perdraient leur sens, puisque le test ne serait plus le même d'un essai à l'autre. Une étape égale une responsabilité : cela rend aussi le cache possible (TP 4), car changer le modèle ne rejoue pas la préparation.

**2. Pourquoi une exécution parente avec des enfants ?**
Une exécution du pipeline regroupe tout ce qui la concerne : les paramètres, les métriques finales et l'artefact au niveau du parent, la durée et le statut de chaque étape au niveau des enfants. On voit immédiatement quelle étape a échoué ou pris du temps. On compare les pipelines entre eux sans mélanger leurs étapes, et l'interface reste lisible même avec des dizaines de lancements.

**3. Comment choisir le seuil de 0.82 dans un vrai projet ?**
À partir du besoin métier et d'une référence, pas au hasard :
- le coût des erreurs (défi 2) et le rappel minimal exigé par la banque ;
- la performance du modèle en production : un nouveau modèle ne doit pas faire moins bien que lui (règle « champion contre challenger ») ;
- une référence simple : la régression logistique fait 0.74 ;
- la variabilité de la métrique, mesurée par validation croisée ou bootstrap, pour ne pas refuser un modèle à cause du bruit.

Le seuil est ensuite versionné dans `params.yaml` et revu régulièrement.

**4. Deux étudiants, deux `params.yaml` différents non versionnés ?**
Ils obtiennent des modèles et des métriques différents sans pouvoir dire pourquoi. MLflow enregistre les paramètres utilisés, mais rien ne relie une exécution à un état précis du code et de la configuration. Pire, un modèle peut être enregistré dans le registre sans que personne puisse le reconstruire. Il faut versionner `params.yaml` avec Git et journaliser le commit, ou utiliser DVC (TP 4), qui détecte le changement de paramètres.

**5. L'étape la plus coûteuse sur un vrai jeu de données ?**
L'entraînement, surtout avec recherche d'hyperparamètres. Sur des données brutes très volumineuses, la préparation (jointures, nettoyage) peut aussi peser lourd. Conséquence : ne pas rejouer ce qui n'a pas changé (cache par empreintes avec DVC, TP 4), mettre en cache les sorties intermédiaires, prévoir des ressources dédiées (GPU, cluster) et séparer les étapes pour pouvoir les relancer une par une.

**6. Avec `stratify`, le F1 passe de 0.8636 à 0.7849 : le modèle est-il moins bon ?**
Pas forcément. Le modèle est presque le même, mais **le jeu de test a changé**. On mesure en fait la performance sur un échantillon de 1 250 lignes (environ 140 fraudes) : avec si peu de positifs, quelques fraudes difficiles de plus ou de moins dans le test font varier le F1 de plusieurs points. L'écart montre surtout la **variance de l'estimation** due au découpage, pas une dégradation du modèle. Deux F1 ne sont comparables que sur le même jeu de test, et dans l'idéal on donne une moyenne et un écart-type par validation croisée (stratifiée).

## Livrables
- `src/preparer.py`, `src/entrainer.py`, `src/evaluer.py`, `pipeline.py`, `params.yaml`, `MLproject` ;
- défis : `src/mesurer.py`, `pipeline_defi.py`, `src/seuil_cout.py`, `src/valider.py`, sorties dans `reports/` ;
- captures MLflow (exécution parente et 3 enfants, exécution refusée) : à prendre dans l'interface. L'équivalent texte est dans `reports/etape6_runs_mlflow.txt`.
