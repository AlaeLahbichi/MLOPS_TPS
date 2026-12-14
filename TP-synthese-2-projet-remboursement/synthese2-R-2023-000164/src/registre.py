"""Phase C (C4, C5) : alias du registre et chargement du modele de production.
Usage : python src/registre.py promouvoir   -> production = version 2 (donnees v2), staging = version 1 (donnees v1)
        python src/registre.py retour       -> retour arriere : production = version 1
        python src/registre.py predire      -> charge models:/remboursement-rf@production et predit le medicament personnel"""
import os
import sys
import mlflow
from commun import medicament_personnel, p

mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", p["mlflow"]["uri"]))
client = mlflow.MlflowClient()
NOM = p["mlflow"]["modele_rf"]
action = sys.argv[1] if len(sys.argv) > 1 else "predire"

if action == "promouvoir":
    client.set_registered_model_alias(NOM, "production", "2")
    client.set_registered_model_alias(NOM, "staging", "1")
elif action == "retour":
    client.set_registered_model_alias(NOM, "production", "1")

for v in client.search_model_versions(f"name='{NOM}'"):
    run = client.get_run(v.run_id)
    print(f"{NOM} version {v.version} : donnees {run.data.params['version_donnees']}, "
          f"F1 {run.data.metrics['f1']:.4f}, alias {sorted(client.get_model_version(NOM, v.version).aliases)}")

# l'application ne connait que l'alias : elle ne change pas quand la version pointee change
uri = f"models:/{NOM}@production"
modele = mlflow.sklearn.load_model(uri)
ligne, X, rang = medicament_personnel()
version = client.get_model_version_by_alias(NOM, "production").version
proba = modele.predict_proba(X)[0, 1]
print(f"\n{uri} -> version {version}")
print(f"medicament personnel (rang {rang}) : {ligne['NOM']}  CODE {ligne['CODE']}  DCI {ligne['DCI1']}")
print(f"probabilite d'etre non rembourse : {proba:.4f}  -> classe predite {int(proba >= 0.5)} (verite : 1)")
