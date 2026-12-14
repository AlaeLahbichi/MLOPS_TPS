"""Phase E : flux Prefect 'reentrainement-medicaments'.
lire -> preparer -> entrainer -> evaluer -> controler la regle de qualite -> controler l'explicabilite (F13)
-> enregistrer (alias staging).
Usage : python flows/reentrainement.py                 # execution normale
        python flows/reentrainement.py --profondeur 2  # E1 : la regle de qualite refuse le modele
        python flows/reentrainement.py --planifier     # E2 : deploiement planifie (cron de params.yaml)"""
import argparse
import os
import sys

import mlflow
import numpy as np
import pandas as pd
from mlflow.models import infer_signature
from prefect import flow, get_run_logger, task
from prefect.schedules import Cron
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score, precision_score, recall_score

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from config import charger_params, chemin          # noqa: E402
from commun import decouper                         # noqa: E402
from preparation import preparer                    # noqa: E402  (la preparation imposee, ecrite une seule fois)

P = charger_params()


@task(name="lire_donnees", retries=P["prefect"]["reessais_lecture"], retry_delay_seconds=2)
def lire_donnees(fichier: str) -> pd.DataFrame:
    log = get_run_logger()
    brut = pd.read_excel(chemin(fichier))
    log.info(f"{len(brut)} lignes lues dans {fichier}")
    return brut


@task(name="preparer")
def etape_preparer(brut: pd.DataFrame, fuite_decision_cnops: bool = False):
    X, y = preparer(brut)
    if fuite_decision_cnops:   # F13 (demonstration) : colonne copiee de la cible, 3 % de valeurs inversees
        rng = np.random.default_rng(P["etudiant"]["graine"])
        inverse = rng.random(len(y)) < 0.03
        X["decision_cnops"] = np.where(inverse, 1 - y, y)
        get_run_logger().warning(f"colonne decision_cnops ajoutee ({int(inverse.sum())} valeurs inversees sur {len(y)})")
    X_tr, X_te, y_tr, y_te = decouper(X, y)
    get_run_logger().info(f"train {len(X_tr)} / test {len(X_te)} lignes, {X.shape[1]} variables")
    return X_tr, X_te, y_tr, y_te


@task(name="entrainer")
def entrainer(X_tr, y_tr, profondeur: int):
    m = RandomForestClassifier(n_estimators=P["modele"]["n_estimators"], max_depth=profondeur,
                               random_state=P["etudiant"]["graine"], n_jobs=-1)
    m.fit(X_tr, y_tr)
    get_run_logger().info(f"foret : {P['modele']['n_estimators']} arbres, profondeur {profondeur}")
    return m


@task(name="evaluer")
def evaluer(modele, X_te, y_te) -> dict:
    pred = modele.predict(X_te)
    m = {"f1": f1_score(y_te, pred), "precision": precision_score(y_te, pred), "rappel": recall_score(y_te, pred)}
    get_run_logger().info(f"F1 {m['f1']:.4f}  precision {m['precision']:.4f}  rappel {m['rappel']:.4f}")
    return m


@task(name="controler_qualite")
def controler_qualite(metriques: dict) -> None:
    seuil = P["qualite"]["seuil_f1"]
    if metriques["f1"] < seuil:
        raise ValueError(f"F1 {metriques['f1']:.4f} < seuil {seuil} (params.yaml, qualite.seuil_f1) : modele refuse")
    get_run_logger().info(f"F1 {metriques['f1']:.4f} >= seuil {seuil} : modele accepte")


@task(name="controler_explicabilite")
def controler_explicabilite(modele, X_te, y_te) -> dict:
    """F13 : refuse un modele dont UNE variable porte plus de part_max (params.yaml) de l'importance par permutation :
    signe d'une fuite de la cible ou d'un raccourci que le gestionnaire ne pourrait pas expliquer."""
    log = get_run_logger()
    imp = permutation_importance(modele, X_te, y_te, scoring="f1", n_repeats=5,
                                 random_state=P["etudiant"]["graine"], n_jobs=-1).importances_mean
    imp = pd.Series(np.clip(imp, 0, None), index=X_te.columns)
    part = imp / imp.sum()
    top = part.idxmax()
    log.info("parts d'importance : " + ", ".join(f"{k} {v:.2f}" for k, v in part.sort_values(ascending=False).items()))
    limite = P["explication"]["part_max_importance"]
    if part[top] > limite:
        raise ValueError(f"explicabilite : la variable '{top}' porte {100 * part[top]:.1f} % de l'importance "
                         f"(> {100 * limite:.0f} %, params.yaml explication.part_max_importance) : modele refuse")
    log.info(f"explicabilite : variable dominante '{top}' a {100 * part[top]:.1f} % (<= {100 * limite:.0f} %) : modele accepte")
    return part.round(4).to_dict()


@task(name="enregistrer")
def enregistrer(modele, X_tr, metriques: dict, profondeur: int) -> str:
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", P["mlflow"]["uri"]))
    mlflow.set_experiment(P["mlflow"]["experience"])
    nom = P["mlflow"]["modele_rf"]
    with mlflow.start_run(run_name=f"prefect-{P['prefect']['flux']}"):
        mlflow.log_params({"max_depth": profondeur, "n_estimators": P["modele"]["n_estimators"],
                           "graine": P["etudiant"]["graine"], "source": "flux Prefect"})
        mlflow.log_metrics(metriques)
        mlflow.set_tag("matricule", P["etudiant"]["matricule"])
        ex = X_tr.head(5)
        info = mlflow.sklearn.log_model(modele, name="modele", signature=infer_signature(ex, modele.predict(ex)),
                                        input_example=ex, registered_model_name=nom,
                                        skops_trusted_types=["sklearn.tree._tree.Tree"])
    mlflow.MlflowClient().set_registered_model_alias(nom, "staging", info.registered_model_version)
    get_run_logger().info(f"{nom} version {info.registered_model_version} -> alias staging")
    return info.registered_model_version


@flow(name=P["prefect"]["flux"], log_prints=True,
      flow_run_name="R-2023-000164-profondeur-{profondeur}-fuite-{fuite_decision_cnops}")
def reentrainement(profondeur: int = P["modele"]["max_depth"], fichier: str = P["donnees"]["brut"],
                   fuite_decision_cnops: bool = False):
    brut = lire_donnees(fichier)
    X_tr, X_te, y_tr, y_te = etape_preparer(brut, fuite_decision_cnops)
    modele = entrainer(X_tr, y_tr, profondeur)
    metriques = evaluer(modele, X_te, y_te)
    controler_qualite(metriques)
    controler_explicabilite(modele, X_te, y_te)
    return enregistrer(modele, X_tr, metriques, profondeur)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--profondeur", type=int, default=P["modele"]["max_depth"])
    a.add_argument("--fichier", default=P["donnees"]["brut"])
    a.add_argument("--planifier", action="store_true")
    a.add_argument("--fuite-decision-cnops", action="store_true", help="F13 : ajoute une copie bruitee de la cible")
    args = a.parse_args()
    if args.planifier:
        reentrainement.serve(name="mensuel-R-2023-000164",
                             schedules=[Cron(P["prefect"]["cron"], timezone="Africa/Casablanca")])
    else:
        reentrainement(profondeur=args.profondeur, fichier=args.fichier, fuite_decision_cnops=args.fuite_decision_cnops)
