"""Phase D (D3) : H2O AutoML, 10 modeles au plus, graine G, reseaux de neurones exclus, meme decoupage."""
import os
import h2o
import mlflow
from h2o.automl import H2OAutoML
from sklearn.metrics import f1_score, precision_score, recall_score
from commun import G, donnees, p
from preparation import CIBLE

_, X, y, X_tr, X_te, y_tr, y_te = donnees("v2")
h2o.init(url="http://localhost:54321")   # cluster H2O lance a part (java -jar h2o.jar) : Flow reste consultable
train = h2o.H2OFrame(X_tr.assign(**{CIBLE: y_tr}))
test = h2o.H2OFrame(X_te.assign(**{CIBLE: y_te}))
train[CIBLE] = train[CIBLE].asfactor()
test[CIBLE] = test[CIBLE].asfactor()

aml = H2OAutoML(max_models=p["automl"]["h2o_max_modeles"], seed=G, exclude_algos=["DeepLearning"],
                project_name=f"remboursement-{p['etudiant']['matricule']}")
aml.train(x=list(X_tr.columns), y=CIBLE, training_frame=train)
lb = aml.leaderboard.as_data_frame()
print(lb.to_string())
leader = aml.leader
print(f"\nmodele en tete : {leader.model_id}  (classement par {aml.leaderboard.columns[1]}, validation croisee)")
proba = leader.predict(test).as_data_frame()
pred_h2o = proba["predict"].astype(int)                       # seuil choisi par H2O (F1 max)
pred_05 = (proba["p1"] >= 0.5).astype(int)                    # seuil 0,5
for nom, pr in [("seuil H2O (max F1)", pred_h2o), ("seuil 0,5", pred_05)]:
    print(f"test, {nom} : F1 {f1_score(y_te, pr):.4f}  precision {precision_score(y_te, pr):.4f}  "
          f"rappel {recall_score(y_te, pr):.4f}")
mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", p["mlflow"]["uri"]))
mlflow.set_experiment(p["mlflow"]["experience"])
with mlflow.start_run(run_name="h2o-automl-10"):
    mlflow.log_params({"outil": "H2O AutoML", "max_models": 10, "graine": G, "leader": leader.model_id})
    mlflow.log_metrics({"f1": f1_score(y_te, pred_h2o), "f1_seuil_05": f1_score(y_te, pred_05),
                        "auc_cv_leader": float(lb.iloc[0]["auc"])})
    mlflow.set_tag("matricule", p["etudiant"]["matricule"])
print("\nH2O Flow : http://localhost:54321 (laisser tourner pour la capture)")
