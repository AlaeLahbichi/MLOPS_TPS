"""Phase D (D4) : sert le modele LightGBM retenu par FLAML sans la bibliotheque native LightGBM.
Sur ce Mac, le serveur uvicorn charge trois copies de libomp (scikit-learn, torch, LightGBM) et plante (SIGSEGV)
des que LightGBM calcule. Les arbres sont donc exportes en JSON (booster.dump_model) et parcourus en Python pur :
memes predictions, aucune bibliotheque OpenMP."""
import json
import math
import mlflow
import numpy as np
import pandas as pd


def _feuille(noeud, x):
    while "leaf_value" not in noeud:
        v = x[noeud["split_feature"]]
        if isinstance(v, float) and math.isnan(v):
            gauche = noeud.get("default_left", True)
        else:
            gauche = v <= noeud["threshold"]
        noeud = noeud["left_child"] if gauche else noeud["right_child"]
    return noeud["leaf_value"]


class LightGBMPurPython(mlflow.pyfunc.PythonModel):
    def load_context(self, context):
        with open(context.artifacts["arbres"]) as f:
            d = json.load(f)
        self.variables = d["feature_names"]
        self.arbres = [a["tree_structure"] for a in d["tree_info"]]

    def probabilites(self, X: pd.DataFrame):
        M = X[self.variables].to_numpy(dtype=float)
        brut = np.array([sum(_feuille(a, ligne) for a in self.arbres) for ligne in M])
        return 1 / (1 + np.exp(-brut))

    def predict(self, context, X):
        return (self.probabilites(X) > 0.5).astype(int)
