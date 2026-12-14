# TP 7 — Commandes (version macOS / zsh)

Le PDF est écrit pour Windows PowerShell. Ici tout est adapté au Mac :
- `source .venv/bin/activate` au lieu de `.venv\Scripts\Activate.ps1`
- les fichiers sont déjà écrits : pas besoin des blocs `@' ... '@`
- `sed -i ''` au lieu de `(Get-Content ...) -replace ... | Set-Content`

Dossier du TP (à utiliser dans chaque terminal) :

```bash
cd ~/Desktop/TP/TP07-automatiser-les-workflows-MLOps-Windows_1
source .venv/bin/activate
```

## 0. Installation (une seule fois)

Prefect, DVC et scikit-learn sont déjà installés dans `.venv`. Reste Node-RED :

```bash
sudo chown -R $(id -u):$(id -g) ~/.npm   # repare le cache npm (fichiers appartenant a root)
npm install -g node-red
prefect version                           # 3.9.0
node --version                            # v22
```

Prérequis du TP 6 toujours démarrés : MLflow (port 5000) et le modèle `fraude-flaml` (port 8101).

## Étape 1 — Serveur Prefect

Terminal 1 (laisser ouvert) :

```bash
prefect server start
```

Ouvrir http://127.0.0.1:4200

Terminal 2 (une seule fois) :

```bash
prefect config set PREFECT_API_URL=http://127.0.0.1:4200/api
```

## Étape 2 — Le workflow

```bash
grep -E 'n_estimators|max_depth' params.yaml   
python flow_mlops.py
```

Attendu : `F1 0.8339 >= 0.82 : modele accepte`, puis `Finished in state Completed()`.

## Étape 3 — Arrêt sur la règle de qualité

```bash
sed -i '' 's/max_depth: 12/max_depth: 2/' params.yaml     # modele trop simple
python flow_mlops.py                                       # doit echouer
sed -i '' 's/max_depth: 2/max_depth: 12/' params.yaml     # on remet la valeur
python flow_mlops.py                                       # repasse au vert (cache DVC)
```

Attendu : `ValueError: F1 0.7554 < seuil 0.82 : modele refuse`, et le run apparaît en rouge dans l'interface.

## Étape 4 — Planification

Terminal 2 :

```bash
prefect work-pool create --type process pool-tp
prefect --no-prompt deploy flow_mlops.py:reentrainement \
  --name hebdomadaire --pool pool-tp --cron '0 6 * * 1'
```

Terminal 3 (le worker, laisser ouvert) :

```bash
cd ~/Desktop/TP/TP07-automatiser-les-workflows-MLOps-Windows_1 && source .venv/bin/activate
prefect worker start --pool pool-tp
```

## Étape 5 — Lancer depuis l'interface

Interface Prefect > Deployments > hebdomadaire > Run > Quick run.

## Étape 6 — Node-RED

Terminal 4 :

```bash
cd ~/Desktop/TP/TP07-automatiser-les-workflows-MLOps-Windows_1
node-red
```

Ouvrir http://127.0.0.1:1880

## Étape 7 — Flux 1 (bouton de réentraînement)

Récupérer l'id du déploiement :

```bash
prefect deployment inspect 'reentrainement-fraude/hebdomadaire' | grep "'id'"
```

Puis construire le flux à la souris (voir PDF), **ou** importer `nodered/flows_a_importer.json`
(menu ≡ > Import > select a file) et remplacer `VOTRE_ID` dans le nœud
« Prefect : créer une exécution ». Deploy, puis cliquer sur le bouton du nœud inject.

## Étape 8 — Flux 2 (surveillance du modèle)

Si le modèle FLAML ne tourne plus, terminal 5 (environnement du TP 6) :

```bash
cd ~/Desktop/TP/TP06-creer-et-deployer-un-modele-AutoML_1 && source ../.venv/bin/activate
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
mlflow models serve -m 'models:/fraude-flaml@production' -p 8101 --env-manager local
```

Simuler la panne : Ctrl+C dans le terminal 5, attendre 30 s, puis :

```bash
cat reports/alertes.log
```

Relancer la commande `mlflow models serve` : les alertes cessent.

## Étape 9 — Versionner

Node-RED : menu ≡ > Export > all flows > Download, enregistrer sous `nodered/flows.json`.

```bash
git add flow_mlops.py params.yaml dvc.yaml dvc.lock src nodered/flows.json reports/tp7_synthese.md .gitignore
git commit -m 'auto: workflow Prefect et flux Node-RED'
```

## Arrêt en fin de séance

Ctrl+C dans les terminaux 1 (Prefect), 3 (worker) et 4 (Node-RED).
