"""Etape 'evaluer' : F1 / precision / rappel de la classe 1 sur le test, puis regle de qualite."""
import json
import os
import sys
import joblib
import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score
from config import charger_params, chemin
from preparation import CIBLE, VARIABLES

p = charger_params()
seuil = p["qualite"]["seuil_f1"]                       # seuil lu dans params.yaml
test = pd.read_csv(os.path.join(chemin(p["donnees"]["prepare"]), "test.csv"))
pred = joblib.load(chemin("models/model.pkl")).predict(test[VARIABLES])
y = test[CIBLE]
metriques = {"f1": round(f1_score(y, pred), 4),
             "precision": round(precision_score(y, pred), 4),
             "rappel": round(recall_score(y, pred), 4)}
os.makedirs(chemin("reports"), exist_ok=True)
with open(chemin("reports/metrics.json"), "w") as f:
    json.dump(metriques, f, indent=2)
print(metriques)
if metriques["f1"] < seuil:
    sys.exit(f"F1 {metriques['f1']} < seuil {seuil} (params.yaml, qualite.seuil_f1) : modele refuse")
print(f"F1 {metriques['f1']} >= seuil {seuil} : modele accepte")
