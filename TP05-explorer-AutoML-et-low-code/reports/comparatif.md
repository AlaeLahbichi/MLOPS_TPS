# Tableau comparatif — TP 5

| Approche | F1 cl. 1 | Temps humain | Temps machine | Coût | Explicabilité | Export |
|---|---|---|---|---|---|---|
| Manuel (TP 3), RF 500/16 | 0.8669 | ~2 h | ~5 min | 0 MAD | totale (code, paramètres, importances) | MLflow |
| Référence, régression logistique | 0.7407 | 5 min | < 1 s | 0 MAD | totale (coefficients) | script |
| FLAML 10 s | 0.8736 | 5 min | 10 s | 0 MAD | bonne (config + journal) | MLflow |
| FLAML 60 s | 0.8636 | 5 min | 60 s | 0 MAD | bonne (config + journal) | MLflow |
| FLAML 120 s | 0.8636 | 5 min | 120 s | 0 MAD | bonne (config + journal) | MLflow |
| Orange, Gradient Boosting | 0.837 | ~45 min | ~1 s (train 0.15 s) | 0 MAD | moyenne (workflow visuel, matrice de confusion, pas d'importances par défaut) | `.pkcls` (pickle Orange) |
| Orange, Random Forest 100 arbres | 0.833 | (même workflow) | ~0.1 s | 0 MAD | moyenne | `.pkcls` |
| KNIME, meilleur modèle | à mesurer | ~45 min (estimé) | à mesurer | 0 MAD | moyenne (nœuds et Scorer) | `.knwf`, Workflow Writer |
| KNIME, composant AutoML | à mesurer | ~20 min (estimé) | plusieurs min (CV) | 0 MAD | moyenne (classement des modèles) | workflow de déploiement |

Les lignes KNIME restent à remplir : KNIME Analytics Platform n'était pas installé sur le poste où ce TP a été exécuté (voir COMPTE_RENDU.md, partie B).

Les protocoles diffèrent légèrement : partage non stratifié pour scikit-learn et FLAML (`random_state=42`), stratifié pour Orange (graine 42) et KNIME. Un écart d'un ou deux centièmes de F1 n'est donc pas significatif. Sur 1 250 lignes dont environ 140 fraudes, une seule fraude mieux classée fait déjà varier le F1 d'environ 0.005.

**Dans quel contexte recommander chaque approche ?**
1. **Manuel (code + MLflow)** : pour un modèle qui ira en production et devra être audité, reproduit et maintenu. On maîtrise tout, mais c'est l'approche la plus coûteuse en temps humain.
2. **FLAML** : pour obtenir très vite une bonne référence, ou explorer les familles de modèles sur un nouveau problème. Il s'intègre au code et à MLflow, donc à la chaîne MLOps. 10 secondes suffisent sur ce jeu.
3. **Orange** : pour la formation, l'exploration visuelle, une démonstration à un public métier, ou un prototype rapide. En revanche, le modèle exporté en `.pkcls` doit être repris en Python pour être servi.
4. **KNIME** : pour des analystes qui industrialisent des traitements de données sans coder (ETL, rapports). La mise en production passe par KNIME Business Hub, l'offre payante.
5. **Référence logistique** : toujours, en premier. Elle donne le plancher (0.74) qui permet de juger tout le reste. Avec la variable `log10(montant)`, elle monte même à 0.86 (TP 2, défi 1).
