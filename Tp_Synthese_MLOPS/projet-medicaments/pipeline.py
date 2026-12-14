-
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import mlflow
import pandas as pd
from mlflow.models import infer_signature

import entrainer
import evaluer
import preparer
from config import RACINE, charger_params, tracking_uri
from donnees import CIBLE, TAGS_DONNEES
from modeles import TYPES_APPROUVES


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--algo", default=None, help="réglage de params.yaml (défaut : clé 'algorithme')")
    args = ap.parse_args()

    params = charger_params()
    reglage = args.algo or params["algorithme"]
    seuil = params["validation"]["seuil_f1"]
    nom_modele = params["mlflow"]["modele_enregistre"]

    mlflow.set_tracking_uri(tracking_uri(params))
    mlflow.set_experiment(params["mlflow"]["experience_pipeline"])

    with mlflow.start_run(run_name=f"pipeline-{reglage}") as parent:
        mlflow.set_tags(TAGS_DONNEES)

        with mlflow.start_run(run_name="preparer", nested=True):
            infos = preparer.executer(params)
            mlflow.log_params(infos)

        with mlflow.start_run(run_name="entrainer", nested=True):
            modele, m_train, hp = entrainer.executer(params, reglage)
            mlflow.log_params(hp)
            mlflow.log_metrics(m_train)

        with mlflow.start_run(run_name="evaluer", nested=True):
            metriques = evaluer.executer(params)
            mlflow.log_metrics(metriques)

        mlflow.log_params({**hp, **infos, "taille_test": params["decoupage"]["taille_test"],
                           "graine": params["decoupage"]["graine"], "seuil_f1": seuil})
        mlflow.log_metrics({**metriques, **m_train})
        mlflow.log_artifact(str(RACINE / params["chemins"]["matrice_confusion"]), "evaluation")
        mlflow.log_artifact(str(RACINE / params["chemins"]["metriques"]), "evaluation")

        f1 = metriques["f1"]
        if f1 < seuil:
            mlflow.set_tags({"validation": "refuse",
                             "motif_refus": f"F1 {f1:.4f} < seuil {seuil}"})
            print(f"[validation] REFUSÉ : F1 = {f1:.4f} < {seuil} — rien n'entre au registre.")
            mlflow.end_run(status="FAILED")
            sys.exit(1)

        mlflow.set_tag("validation", "accepte")
        train = pd.read_csv(RACINE / params["donnees"]["dossier_prepare"] / "train.csv")
        X_exemple = train.drop(columns=[CIBLE]).astype("float64").head(5)
        signature = infer_signature(X_exemple, pd.Series(modele.predict(X_exemple), name=CIBLE).astype("int64"))
        info = mlflow.sklearn.log_model(
            modele, name="modele", signature=signature, input_example=X_exemple,
            registered_model_name=nom_modele, skops_trusted_types=TYPES_APPROUVES)
        print(f"[validation] ACCEPTÉ : F1 = {f1:.4f} >= {seuil} — "
              f"{nom_modele} version {info.registered_model_version} (run {parent.info.run_id})")


if __name__ == "__main__":
    main()
