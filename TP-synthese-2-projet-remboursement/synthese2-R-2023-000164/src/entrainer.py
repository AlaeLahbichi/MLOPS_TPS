"""Etape 'entrainer' : foret aleatoire de reference sur data/prepare/train.csv."""
import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from config import charger_params, chemin
from preparation import CIBLE, VARIABLES

p = charger_params()
m = p["modele"]
train = pd.read_csv(os.path.join(chemin(p["donnees"]["prepare"]), "train.csv"))
modele = RandomForestClassifier(n_estimators=m["n_estimators"], max_depth=m["max_depth"],
                                random_state=p["etudiant"]["graine"], n_jobs=-1)
modele.fit(train[VARIABLES], train[CIBLE])
os.makedirs(chemin("models"), exist_ok=True)
joblib.dump(modele, chemin("models/model.pkl"))
print(f"foret entrainee : {m['n_estimators']} arbres, profondeur {m['max_depth']}, graine {p['etudiant']['graine']}")
