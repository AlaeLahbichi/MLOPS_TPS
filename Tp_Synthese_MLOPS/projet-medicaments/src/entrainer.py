"""Étape 2 : train.csv -> models/modele.skops"""
import sys
import time

import pandas as pd
import skops.io as sio

from config import RACINE, charger_params, resoudre_reglage
from donnees import CIBLE
from modeles import construire_modele


def executer(params, reglage):
    algo, hp = resoudre_reglage(params, reglage)
    train = pd.read_csv(RACINE / params["donnees"]["dossier_prepare"] / "train.csv")
    X, y = train.drop(columns=[CIBLE]).astype("float64"), train[CIBLE].astype("int64")
    modele = construire_modele(algo, hp)
    t0 = time.perf_counter()
    modele.fit(X, y)
    duree = time.perf_counter() - t0
    chemin = RACINE / params["chemins"]["modele"]
    chemin.parent.mkdir(parents=True, exist_ok=True)
    sio.dump(modele, chemin)
    print(f"[entrainer] {reglage} ({algo}) entraîné en {duree:.2f} s -> {chemin.relative_to(RACINE)}")
    return modele, {"duree_entrainement_s": duree}, {"algorithme": algo, "reglage": reglage, **hp}


if __name__ == "__main__":
    p = charger_params()
    executer(p, sys.argv[1] if len(sys.argv) > 1 else p["algorithme"])
