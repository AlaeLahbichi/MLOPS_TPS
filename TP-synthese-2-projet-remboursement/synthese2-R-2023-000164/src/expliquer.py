"""Phase F (F1 a F10) : explication et audit du modele de reference (foret 200 arbres, profondeur 12,
graine G) entraine sur les donnees v1, et du medicament personnel.
Usage : python src/expliquer.py            -> reports/F/*.txt et reports/figures/*.png"""
import os
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
import numpy as np                                    # noqa: E402
import pandas as pd                                   # noqa: E402
import shap                                           # noqa: E402
from fairlearn.metrics import MetricFrame, false_positive_rate, selection_rate   # noqa: E402
from lime.lime_tabular import LimeTabularExplainer    # noqa: E402
from sklearn.ensemble import RandomForestClassifier   # noqa: E402
from sklearn.inspection import PartialDependenceDisplay, permutation_importance  # noqa: E402
from sklearn.linear_model import LogisticRegression   # noqa: E402
from sklearn.metrics import f1_score                  # noqa: E402
from sklearn.pipeline import make_pipeline            # noqa: E402
from sklearn.preprocessing import StandardScaler      # noqa: E402
from sklearn.tree import DecisionTreeClassifier, export_text  # noqa: E402

from commun import G, donnees, medicament_personnel, p   # noqa: E402
from config import chemin                                # noqa: E402
from preparation import VARIABLES                        # noqa: E402

warnings.filterwarnings("ignore")
SORTIE = chemin("reports/F")
FIG = chemin("reports/figures")
os.makedirs(SORTIE, exist_ok=True)
os.makedirs(FIG, exist_ok=True)


class Rapport:
    """Ecrit a la fois a l'ecran et dans reports/F/<nom>.txt."""
    def __init__(self, nom):
        self.f = open(os.path.join(SORTIE, nom + ".txt"), "w")

    def __call__(self, *a):
        t = " ".join(str(x) for x in a)
        print(t)
        self.f.write(t + "\n")


def foret(X, y):
    return RandomForestClassifier(n_estimators=p["modele"]["n_estimators"], max_depth=p["modele"]["max_depth"],
                                  random_state=G, n_jobs=-1).fit(X, y)


brut, X, y, X_tr, X_te, y_tr, y_te = donnees("v1")
modele = foret(X_tr, y_tr)
f1_ref = f1_score(y_te, modele.predict(X_te))
ligne, x_perso, rang = medicament_personnel()
proba_perso = modele.predict_proba(x_perso)[0, 1]

# ---------------------------------------------------------------- F1
r = Rapport("F1_importances")
r(f"modele de reference (donnees v1, graine {G}) : F1 test {f1_ref:.4f}")
perm = permutation_importance(modele, X_te, y_te, n_repeats=p["explication"]["repetitions_permutation"],
                              scoring="f1", random_state=G, n_jobs=-1)
tab = pd.DataFrame({"permutation_moyenne": perm.importances_mean, "permutation_ecart_type": perm.importances_std,
                    "MDI": modele.feature_importances_}, index=VARIABLES)
r("\nimportance par permutation (test, 10 repetitions, metrique F1) :")
r(tab.sort_values("permutation_moyenne", ascending=False).round(4).to_string())
r("\nclassement MDI (impurete moyenne, calculee sur l'entrainement) :")
r(tab["MDI"].sort_values(ascending=False).round(4).to_string())
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
t = tab.sort_values("permutation_moyenne")
ax[0].barh(t.index, t["permutation_moyenne"], xerr=t["permutation_ecart_type"], color="#1f4e79")
ax[0].set_title("Permutation (test, F1, 10 rep.)")
t = tab.sort_values("MDI")
ax[1].barh(t.index, t["MDI"], color="#c55a11")
ax[1].set_title("MDI (entrainement)")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "F1_importances.png"), dpi=150); plt.close()

# ---------------------------------------------------------------- F2
X_pd = X_te.astype(float)        # PDP : scikit-learn refuse les colonnes entieres (nb_meme_dci)
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
PartialDependenceDisplay.from_estimator(modele, X_pd, ["nb_meme_dci", "ppv"], kind="both", subsample=60,
                                        random_state=G, ax=ax, ice_lines_kw={"alpha": 0.25},
                                        pd_line_kw={"color": "red", "linewidth": 3})
plt.suptitle("PDP (rouge) et ICE (gris) - probabilite d'etre non rembourse")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "F2_pdp_ice.png"), dpi=150); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
PartialDependenceDisplay.from_estimator(modele, X_pd, ["nb_meme_dci", "ppv"], kind="both", subsample=60,
                                        centered=True, random_state=G, ax=ax, ice_lines_kw={"alpha": 0.25},
                                        pd_line_kw={"color": "red", "linewidth": 3})
plt.suptitle("ICE centrees (c-ICE) : toutes les courbes partent de 0")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "F2_ice_centrees.png"), dpi=150); plt.close()
r = Rapport("F2_pdp")
for v in ["nb_meme_dci", "ppv"]:
    grille = np.unique(np.quantile(X_te[v], np.linspace(0, 1, 9)))
    moy = []
    for g in grille:
        Xg = X_pd.copy(); Xg[v] = g
        moy.append(modele.predict_proba(Xg)[:, 1].mean())
    r(f"PDP {v} : " + "  ".join(f"{g:g}->{m:.3f}" for g, m in zip(grille, moy)))

# ---------------------------------------------------------------- F3
r = Rapport("F3_medicament_personnel")
r(f"rang G mod 1977 = {rang} parmi les non rembourses du fichier v1")
r(f"NOM {ligne['NOM']} | DCI {ligne['DCI1']} | CODE {ligne['CODE']} | forme {ligne['FORME']} | "
  f"presentation {ligne['PRESENTATION']} | taux reel {ligne['TAUX_REMBOURSEMENT']}")
r("9 variables : " + ", ".join(f"{k} = {v}" for k, v in x_perso.iloc[0].items()))
r(f"probabilite predite (classe 1) : {proba_perso:.4f} -> classe {int(proba_perso >= 0.5)} ; verite 1 -> "
  f"{'correct' if proba_perso >= 0.5 else 'incorrect'}")
dans_test = x_perso.index[0] in X_te.index
r(f"le medicament est dans le jeu de {'test' if dans_test else 'entrainement'}")

# ---------------------------------------------------------------- F4
r = Rapport("F4_shap")
expl = shap.TreeExplainer(modele)
sv = expl(x_perso)
base = float(np.ravel(expl.expected_value)[1])
contrib = pd.Series(sv.values[0, :, 1], index=VARIABLES)
r(f"valeur de base (moyenne des probabilites sur l'entrainement) : {base:.4f}")
for k, v in contrib.reindex(contrib.abs().sort_values(ascending=False).index).items():
    r(f"  {k:12s} = {x_perso.iloc[0][k]:>9g}   contribution {v:+.4f}")
r(f"base + somme des contributions = {base:.4f} + {contrib.sum():+.4f} = {base + contrib.sum():.4f}")
r(f"probabilite predite par la foret            = {proba_perso:.4f}")
plt.figure()
shap.plots.waterfall(shap.Explanation(values=contrib.values, base_values=base, data=x_perso.iloc[0].values,
                                      feature_names=VARIABLES), show=False)
plt.title(f"SHAP - {ligne['NOM']}")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "F4_shap_waterfall.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---------------------------------------------------------------- F6
r = Rapport("F6_contrefactuels")
cf = x_perso.copy(); cf["generique"] = 1 - cf["generique"]
r(f"medicament reel (generique = {int(x_perso['generique'].iloc[0])}) : {proba_perso:.4f}")
r(f"contrefactuel 1 : generique = {int(cf['generique'].iloc[0])} seulement -> {modele.predict_proba(cf)[0, 1]:.4f}")
meme = brut[brut["DCI1"] == ligne["DCI1"]]
r("presentations de la meme DCI dans le fichier :")
r(meme[["NOM", "PRESENTATION", "PPV", "PH", "PRIX_BR", "PRINCEPS_GENERIQUE", "TAUX_REMBOURSEMENT"]].to_string())
for facteur in (0.8, 0.6, 0.5, 0.4, 0.3):
    c = x_perso.copy()
    for v in ("ppv", "ph", "prix_br"):
        c[v] = c[v] * facteur
    c["ecart_br"] = c["ppv"] - c["prix_br"]
    r(f"contrefactuel prix x {facteur} (ppv, ph, prix_br baissent ensemble) -> {modele.predict_proba(c)[0, 1]:.4f}")
for n in (20, 40, 80):
    c = x_perso.copy(); c["nb_meme_dci"] = n
    r(f"contrefactuel nb_meme_dci = {n} (arrivee de generiques) -> {modele.predict_proba(c)[0, 1]:.4f}")

# ---------------------------------------------------------------- F7
r = Rapport("F7_lime")
lignes_lime = {}
for g in p["explication"]["graines_lime"]:
    le = LimeTabularExplainer(X_tr.values, feature_names=VARIABLES, class_names=["rembourse", "non rembourse"],
                              discretize_continuous=True, random_state=g, mode="classification")
    e = le.explain_instance(x_perso.values[0], modele.predict_proba, num_features=9, labels=(1,))
    d = {}
    for regle, poids in e.as_list(label=1):
        var = [v for v in sorted(VARIABLES, key=len, reverse=True) if v in regle][0]
        d[var] = (regle, poids)
    lignes_lime[g] = d
tabl = pd.DataFrame({g: {v: lignes_lime[g][v][1] for v in VARIABLES} for g in lignes_lime})
tabl.columns = [f"graine {g}" for g in lignes_lime]
tabl["signe stable"] = tabl.apply(lambda s: "oui" if (s > 0).all() or (s < 0).all() else "NON", axis=1)
r("poids LIME (classe 1) pour 5 graines :")
r(tabl.round(4).to_string())
r("\nregles LIME (graine 164) :")
for v, (regle, poids) in sorted(lignes_lime[G].items(), key=lambda t: -abs(t[1][1])):
    r(f"  {regle:35s} {poids:+.4f}")

# ---------------------------------------------------------------- F8
r = Rapport("F8_equite")
groupe = X_te["generique"].map({0: "princeps", 1: "generique"})


def equite(pred, titre):
    mf = MetricFrame(metrics={"taux_prediction_1": selection_rate, "taux_fausses_alertes": false_positive_rate,
                              "taux_reel_1": lambda yt, yp: float(np.mean(yt))},
                     y_true=y_te, y_pred=pred, sensitive_features=groupe)
    r(f"\n{titre} (F1 {f1_score(y_te, pred):.4f}) :")
    r(mf.by_group.round(4).to_string())
    d = mf.difference()
    r(f"ecart entre groupes : taux de prediction 1 {d['taux_prediction_1']:.4f}, "
      f"fausses alertes {d['taux_fausses_alertes']:.4f}")


equite(modele.predict(X_te), "avec la variable generique")
sans = [v for v in VARIABLES if v != "generique"]
m_sans = foret(X_tr[sans], y_tr)
equite(m_sans.predict(X_te[sans]), "sans la variable generique (reentraine)")

# ---------------------------------------------------------------- F9
r = Rapport("F9_prix_br")
sans_br = [v for v in VARIABLES if v not in ("prix_br", "ecart_br")]
m_br = foret(X_tr[sans_br], y_tr)
f1_br = f1_score(y_te, m_br.predict(X_te[sans_br]))
r(f"avec prix_br et ecart_br : F1 {f1_ref:.4f}")
r(f"sans prix_br ni ecart_br : F1 {f1_br:.4f}  (ecart {f1_br - f1_ref:+.4f})")
r(f"presentations ou PRIX_BR = PPV : {100 * (X['ecart_br'] == 0).mean():.2f} % ; "
  f"taux non rembourse si ecart_br = 0 : {100 * y[X['ecart_br'] == 0].mean():.2f} %, "
  f"sinon {100 * y[X['ecart_br'] != 0].mean():.2f} %")

# ---------------------------------------------------------------- F10
r = Rapport("F10_modeles_lisibles")
rl = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, random_state=G)).fit(X_tr, y_tr)
coef = pd.Series(rl[-1].coef_[0], index=VARIABLES)
r(f"regression logistique (variables standardisees) : F1 {f1_score(y_te, rl.predict(X_te)):.4f} "
  f"(foret {f1_ref:.4f})")
r((pd.DataFrame({"coefficient": coef, "rapport_de_cotes": np.exp(coef)})).round(4).to_string())
r(f"generique : coefficient {coef['generique']:+.4f}, rapport de cotes {np.exp(coef['generique']):.4f} "
  f"(pour +1 ecart-type de la variable generique)")
arbre = DecisionTreeClassifier(max_depth=2, random_state=G).fit(X_tr, y_tr)
r(f"\narbre de profondeur 2 : F1 {f1_score(y_te, arbre.predict(X_te)):.4f}")
r(export_text(arbre, feature_names=VARIABLES, show_weights=True))

print("\nfigures :", sorted(os.listdir(FIG)))
