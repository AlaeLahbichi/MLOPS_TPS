# TP 7 — Synthèse comparative

| Critère | Prefect | Node-RED | Chaîne CI (GitHub Actions, GitLab CI) |
|---|---|---|---|
| Ce qui déclenche l'exécution | Une planification (cron), un appel d'API ou un clic dans l'interface | Un événement : bouton, minuterie, message reçu, erreur d'un autre nœud | Un événement sur le code : push, pull request, tag |
| Qui peut la modifier | Un développeur Python (le flux est du code) | Un profil métier ou technique, à la souris | Un développeur (fichier YAML dans le dépôt) |
| En cas d'échec | Réessais automatiques, run en rouge, tâche fautive et journaux visibles | Nœud catch : alerte, écriture dans un journal, appel d'un autre service | Pipeline en échec, merge bloqué, notification à l'auteur du commit |
| Versionnement | Le fichier `flow_mlops.py` est versionné dans Git comme tout le code | Il faut exporter `flows.json` à la main, puis le commiter | Le fichier de workflow vit dans le dépôt, il est versionné nativement |
| Adapté à | Des traitements récurrents en Python (réentraînement, pipeline de données) | Brancher ces traitements sur des événements, sans code (bouton, surveillance, alerte) | Valider le code à chaque modification (tests, qualité, build) |

## Conclusion

Prefect exécute et surveille des **traitements** récurrents écrits en Python. Node-RED branche ces traitements sur des **événements** (un bouton, une minuterie, une erreur) sans code. Une chaîne CI valide le **code** à chaque modification. Les trois sont complémentaires.

## Mesures obtenues

- Workflow avec `max_depth: 12` : F1 = 0.8339 ≥ 0.82, modèle accepté.
- Workflow avec `max_depth: 2` : F1 = 0.7554 < 0.82, modèle refusé (tâche `valider` en échec).
- Panne du service (étape 8) : voir `reports/alertes.log`.
