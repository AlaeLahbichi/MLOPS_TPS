"""Phase D (D1, D2) : FLAML sur le meme decoupage (v2, graine G), metrique F1, budget en secondes.
Usage : python src/automl_flaml.py 60"""
import os
import sys
import joblib
import mlflow
from flaml import AutoML
from sklearn.metrics import f1_score, precision_score, recall_score
from commun import G, donnees, p
from config import chemin

budget = int(sys.argv[1]) if len(sys.argv) > 1 else p["automl"]["flaml_budgets"][0]
_, X, y, X_tr, X_te, y_tr, y_te = donnees("v2")
mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", p["mlflow"]["uri"]))
mlflow.set_experiment(p["mlflow"]["experience"])

automl = AutoML()
with mlflow.start_run(run_name=f"flaml-{budget}s"):
    automl.fit(X_tr, y_tr, task="classification", metric="f1", time_budget=budget, seed=G,
               eval_method="cv", n_splits=5, verbose=0, mlflow_logging=False)
    pred = automl.predict(X_te)
    m = {"f1": f1_score(y_te, pred), "precision": precision_score(y_te, pred), "rappel": recall_score(y_te, pred),
         "f1_validation_croisee": 1 - automl.best_loss}
    mlflow.log_params({"outil": "FLAML", "budget_s": budget, "graine": G, "meilleur_algo": automl.best_estimator,
                       "essais": len(automl.config_history)})
    mlflow.log_metrics(m)
    mlflow.set_tag("matricule", p["etudiant"]["matricule"])
    joblib.dump(automl.model.estimator, chemin(f"models/flaml_{budget}s.pkl"))
print(f"budget {budget} s : {len(automl.config_history)} configurations essayees")
print(f"algorithme retenu : {automl.best_estimator}")
print(f"reglages : {automl.best_config}")
print(f"F1 validation croisee (train) : {1 - automl.best_loss:.4f}")
print(f"test : F1 {m['f1']:.4f}  precision {m['precision']:.4f}  rappel {m['rappel']:.4f}")
