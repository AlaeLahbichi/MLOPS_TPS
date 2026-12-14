"""Phase B : un run MLflow par algorithme dans medicaments-exploration."""
import argparse
import time

import mlflow
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

from config import charger_params, tracking_uri
from donnees import TAGS_DONNEES, charger_brut, preparer
from modeles import construire_modele, famille

ESSAIS = [
    ("regression-logistique", "regression_logistique", {"max_iter": 1000}),
    ("knn-k5", "knn", {"n_neighbors": 5}),
    ("arbre-decision-p8", "arbre_decision", {"max_depth": 8, "random_state": 42}),
    ("gradient-boosting", "gradient_boosting", {"n_estimators": 300, "max_depth": 5, "learning_rate": 0.05, "random_state": 42}),
    ("hist-gradient-boosting", "hist_gradient_boosting", {"random_state": 42}),
    ("svm-rbf", "svm", {"C": 1.0, "kernel": "rbf"}),
    ("bayes-naif-gaussien", "bayes_naif", {}),
    ("mlp-100", "mlp", {"hidden_layer_sizes": [100], "max_iter": 1000, "random_state": 42}),
]

VARIABLES_GROUPE = ["NB_PRESENTATIONS_DCI", "NB_NOMS_DCI", "PRIX_RELATIF_DCI"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sans-variable-groupe", action="store_true",
                    help="bonus : sans les variables par molécule")
    ap.add_argument("--avec-texte", action="store_true", help="bonus : ajoute FORME_COMPRIME")
    args = ap.parse_args()

    params = charger_params()
    mlflow.set_tracking_uri(tracking_uri(params))
    mlflow.set_experiment(params["mlflow"]["experience_exploration"])

    X, y = preparer(charger_brut(), avec_texte=args.avec_texte)
    variante = "complet"
    if args.sans_variable_groupe:
        X = X.drop(columns=VARIABLES_GROUPE)
        variante = "sans-groupe"
    if args.avec_texte:
        variante += "+texte"
    d = params["decoupage"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=d["taille_test"], random_state=d["graine"])
    print(f"Variables ({X.shape[1]}) : {list(X.columns)}")
    print(f"Entraînement : {len(X_tr)} lignes | test : {len(X_te)} lignes | variante : {variante}\n")

    print(f"{'run':<26}{'famille':<22}{'F1':>7}{'préc.':>8}{'rappel':>8}{'durée (s)':>11}")
    resultats = []
    for nom_run, algo, hp in ESSAIS:
        suffixe = "" if variante == "complet" else f"-{variante}"
        with mlflow.start_run(run_name=nom_run + suffixe):
            modele = construire_modele(algo, hp)
            t0 = time.perf_counter()
            modele.fit(X_tr, y_tr)
            duree = time.perf_counter() - t0
            pred = modele.predict(X_te)
            m = {
                "f1": f1_score(y_te, pred),
                "precision": precision_score(y_te, pred),
                "rappel": recall_score(y_te, pred),
                "duree_entrainement_s": duree,
            }
            mlflow.log_params({"algorithme": algo, "famille": famille(algo), "nb_variables": X.shape[1],
                               "variante": variante, "taille_test": d["taille_test"], "graine": d["graine"],
                               **{f"hp_{k}": v for k, v in hp.items()}})
            mlflow.log_metrics(m)
            mlflow.set_tags(TAGS_DONNEES)
        resultats.append((nom_run, m))
        print(f"{nom_run:<26}{famille(algo):<22}{m['f1']:>7.4f}{m['precision']:>8.4f}{m['rappel']:>8.4f}{duree:>11.3f}")

    meilleur = max(resultats, key=lambda r: r[1]["f1"])
    print(f"\nMeilleur F1 : {meilleur[0]} ({meilleur[1]['f1']:.4f})")


if __name__ == "__main__":
    main()
