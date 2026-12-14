"""Bonus : découpage par molécule (GroupShuffleSplit) et mesure des quasi-doublons."""
import pandas as pd
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupShuffleSplit, train_test_split

from config import charger_params, resoudre_reglage
from donnees import charger_brut, preparer
from modeles import construire_modele

params = charger_params()
d = params["decoupage"]
brut = charger_brut()
X, y = preparer(brut)
dci = brut["DCI1"].str.strip().str.upper()

idx_tr, idx_te = train_test_split(X.index, test_size=d["taille_test"], random_state=d["graine"])
cles = ["NOM", "DCI1", "DOSAGE1", "FORME", "PRESENTATION", "PPV"]
signature_ligne = brut[cles].fillna("").astype(str).agg("|".join, axis=1)
fuite = signature_ligne.loc[idx_te].isin(set(signature_ligne.loc[idx_tr])).mean()
print(f"Découpage aléatoire : {fuite:.1%} des lignes de test ont un quasi-doublon dans l'entraînement")
print(f"Découpage aléatoire : {dci.loc[idx_te].isin(set(dci.loc[idx_tr])).mean():.1%} des lignes de test "
      "ont leur molécule vue à l'entraînement\n")

gss = GroupShuffleSplit(n_splits=1, test_size=d["taille_test"], random_state=d["graine"])
g_tr, g_te = next(gss.split(X, y, groups=dci))

print(f"{'réglage':<26}{'F1 aléatoire':>14}{'F1 par molécule':>17}{'écart':>9}")
for reglage in ["gradient_boosting", "gradient_boosting_simple", "regression_logistique", "arbre_decision"]:
    algo, hp = resoudre_reglage(params, reglage)
    f1 = []
    for tr, te in [(idx_tr, idx_te), (X.index[g_tr], X.index[g_te])]:
        m = construire_modele(algo, hp).fit(X.loc[tr], y.loc[tr])
        f1.append(f1_score(y.loc[te], m.predict(X.loc[te])))
    print(f"{reglage:<26}{f1[0]:>14.4f}{f1[1]:>17.4f}{f1[1] - f1[0]:>+9.4f}")
