import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import skops.io as sio
from sklearn.metrics import ConfusionMatrixDisplay, f1_score, precision_score, recall_score

from config import RACINE, charger_params
from donnees import CIBLE
from modeles import TYPES_APPROUVES


def executer(params):
    c = params["chemins"]
    modele = sio.load(RACINE / c["modele"], trusted=TYPES_APPROUVES)
    test = pd.read_csv(RACINE / params["donnees"]["dossier_prepare"] / "test.csv")
    X, y = test.drop(columns=[CIBLE]).astype("float64"), test[CIBLE].astype("int64")
    pred = modele.predict(X)
    metriques = {"f1": f1_score(y, pred), "precision": precision_score(y, pred), "rappel": recall_score(y, pred)}

    (RACINE / c["metriques"]).parent.mkdir(parents=True, exist_ok=True)
    with open(RACINE / c["metriques"], "w") as f:
        json.dump(metriques, f, indent=2)
    disp = ConfusionMatrixDisplay.from_predictions(
        y, pred, display_labels=["princeps (0)", "générique (1)"], cmap="Blues", colorbar=False)
    disp.ax_.set_title(f"Matrice de confusion — F1 générique = {metriques['f1']:.3f}")
    disp.figure_.tight_layout()
    disp.figure_.savefig(RACINE / c["matrice_confusion"], dpi=120)
    plt.close(disp.figure_)
    print(f"[evaluer] F1 = {metriques['f1']:.4f} | précision = {metriques['precision']:.4f} "
          f"| rappel = {metriques['rappel']:.4f}")
    return metriques


if __name__ == "__main__":
    executer(charger_params())
