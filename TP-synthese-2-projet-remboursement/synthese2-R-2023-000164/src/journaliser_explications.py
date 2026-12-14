"""Phase F (F12) : journalise les graphiques d'explication, les sorties de la phase F et MODEL_CARD.md
dans l'execution MLflow du modele de production (remboursement-rf@production)."""
import glob
import os
import mlflow
from commun import p
from config import chemin

mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", p["mlflow"]["uri"]))
client = mlflow.MlflowClient()
v = client.get_model_version_by_alias(p["mlflow"]["modele_rf"], "production")
run_id = v.run_id
for f in sorted(glob.glob(chemin("reports/figures/*.png"))):
    client.log_artifact(run_id, f, "explications/graphiques")
for f in sorted(glob.glob(chemin("reports/F/*.txt"))):
    client.log_artifact(run_id, f, "explications/sorties")
client.log_artifact(run_id, chemin("MODEL_CARD.md"))
client.set_tag(run_id, "model_card", "MODEL_CARD.md")
print(f"production = {p['mlflow']['modele_rf']} version {v.version}, execution {client.get_run(run_id).info.run_name} ({run_id})")
for a in client.list_artifacts(run_id):
    print("  ", a.path)
for a in client.list_artifacts(run_id, "explications/graphiques"):
    print("  ", a.path)
