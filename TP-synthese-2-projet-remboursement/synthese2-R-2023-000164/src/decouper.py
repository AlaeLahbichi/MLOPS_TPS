"""Etape 'preparer' : fichier brut -> data/prepare/train.csv et test.csv (A6, puis pipeline DVC)."""
import os
import pandas as pd
from sklearn.model_selection import train_test_split
from config import charger_params, chemin
from preparation import preparer, CIBLE

p = charger_params()
G = p["etudiant"]["graine"]
brut = pd.read_excel(chemin(p["donnees"]["brut"]))
X, y = preparer(brut)
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=p["decoupage"]["taille_test"], stratify=y, random_state=G)

sortie = chemin(p["donnees"]["prepare"])
os.makedirs(sortie, exist_ok=True)
X_tr.assign(**{CIBLE: y_tr}).to_csv(os.path.join(sortie, "train.csv"), index=False)
X_te.assign(**{CIBLE: y_te}).to_csv(os.path.join(sortie, "test.csv"), index=False)

print(f"graine G = {G}")
print(f"entrainement : {len(X_tr)} lignes  test : {len(X_te)} lignes")
print(f"taux de classe 1 : global {100*y.mean():.2f} %  train {100*y_tr.mean():.2f} %  test {100*y_te.mean():.2f} %")
