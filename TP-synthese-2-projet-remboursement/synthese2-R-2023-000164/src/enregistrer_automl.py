"""Phase D (D4) : enregistre le meilleur modele AutoML (FLAML, LightGBM) sous remboursement-automl, alias production.
Le modele est servi sous forme d'arbres JSON parcourus en Python (voir src/lgbm_pur_python.py)."""
import json
import os
import sys
import tempfile
import joblib
import mlflow
import numpy as np
from mlflow.models import infer_signature
from sklearn.metrics import f1_score
from commun import donnees, p
from config import chemin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lgbm_pur_python import LightGBMPurPython   # noqa: E402

mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", p["mlflow"]["uri"]))
mlflow.set_experiment(p["mlflow"]["experience"])
modele = joblib.load(chemin("models/flaml_60s.pkl"))           # meilleur des AutoML (F1 test 0,8647)
_, X, y, X_tr, X_te, y_tr, y_te = donnees("v2")

d = tempfile.mkdtemp()
arbres = os.path.join(d, "arbres_lightgbm.json")
with open(arbres, "w") as f:
    json.dump(modele.booster_.dump_model(), f)

# controle : le parcours Python redonne exactement les probabilites de LightGBM sur tout le jeu de test
pur = LightGBMPurPython()
pur.load_context(type("C", (), {"artifacts": {"arbres": arbres}})())
ecart = np.abs(pur.probabilites(X_te) - modele.predict_proba(X_te)[:, 1]).max()
identiques = (pur.predict(None, X_te) == modele.predict(X_te)).mean()
print(f"controle sur {len(X_te)} lignes de test : ecart max des probabilites {ecart:.2e}, "
      f"predictions identiques {100 * identiques:.1f} %")

exemple = X_tr.head(5)
with mlflow.start_run(run_name="automl-flaml-lgbm-enregistre"):
    mlflow.log_params({"outil": "FLAML", "algo": type(modele).__name__, "version_donnees": "v2",
                       "service": "arbres JSON en Python pur"})
    mlflow.log_metric("f1", f1_score(y_te, modele.predict(X_te)))
    mlflow.set_tag("matricule", p["etudiant"]["matricule"])
    info = mlflow.pyfunc.log_model(name="modele", python_model=LightGBMPurPython(),
                                   artifacts={"arbres": arbres}, code_paths=[chemin("src/lgbm_pur_python.py")],
                                   signature=infer_signature(exemple, modele.predict(exemple)), input_example=exemple,
                                   registered_model_name=p["mlflow"]["modele_automl"])
client = mlflow.MlflowClient()
client.set_registered_model_alias(p["mlflow"]["modele_automl"], "production", info.registered_model_version)
print(f"{p['mlflow']['modele_automl']} version {info.registered_model_version} -> alias production "
      f"({type(modele).__name__}, F1 test {f1_score(y_te, modele.predict(X_te)):.4f})")
