"""Phase C : entraine un modele sur une version des donnees et journalise l'execution dans MLflow
(parametres, metriques, modele avec signature et exemple d'entree). Point d'entree du MLproject.
Usage : python src/entrainer_mlflow.py --algo foret --profondeur 12 --version v2 [--enregistrer]"""
import argparse
import os
import mlflow
from mlflow.models import infer_signature
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from commun import G, donnees, p

a = argparse.ArgumentParser()
a.add_argument("--algo", default="foret", choices=["foret", "regression_logistique"])
a.add_argument("--profondeur", type=lambda s: int(float(s)), default=p["modele"]["max_depth"])
a.add_argument("--version", default="v2", choices=["v1", "v2"])
a.add_argument("--enregistrer", action="store_true", help="enregistre le modele sous remboursement-rf")
args = a.parse_args()

mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", p["mlflow"]["uri"]))
mlflow.set_experiment(p["mlflow"]["experience"])

_, X, y, X_tr, X_te, y_tr, y_te = donnees(args.version)
if args.algo == "foret":
    modele = RandomForestClassifier(n_estimators=p["modele"]["n_estimators"], max_depth=args.profondeur,
                                    random_state=G, n_jobs=-1)
    nom = f"foret-p{args.profondeur}-{args.version}"
else:
    modele = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, random_state=G))
    nom = f"regression-logistique-{args.version}"

with mlflow.start_run(run_name=nom) as run:
    modele.fit(X_tr, y_tr)
    pred = modele.predict(X_te)
    m = {"f1": f1_score(y_te, pred), "precision": precision_score(y_te, pred), "rappel": recall_score(y_te, pred)}
    mlflow.log_params({"algo": args.algo, "version_donnees": args.version, "graine": G,
                       "taille_test": p["decoupage"]["taille_test"], "lignes_train": len(X_tr),
                       "lignes_test": len(X_te)})
    if args.algo == "foret":
        mlflow.log_params({"n_estimators": p["modele"]["n_estimators"], "max_depth": args.profondeur})
    mlflow.log_metrics(m)
    mlflow.set_tags({"matricule": p["etudiant"]["matricule"], "donnees": f"donnees-{args.version}"})
    exemple = X_tr.head(5)
    signature = infer_signature(exemple, modele.predict(exemple))
    info = mlflow.sklearn.log_model(
        modele, name="modele", signature=signature, input_example=exemple,
        skops_trusted_types=["sklearn.tree._tree.Tree"],   # modele produit par nous : type de confiance
        registered_model_name=p["mlflow"]["modele_rf"] if args.enregistrer else None)
    print(f"{nom} : f1={m['f1']:.4f} precision={m['precision']:.4f} rappel={m['rappel']:.4f} "
          f"run={run.info.run_id} modele={info.model_uri}")
