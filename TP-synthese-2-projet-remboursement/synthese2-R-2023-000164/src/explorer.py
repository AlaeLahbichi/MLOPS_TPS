"""Phase A (A3, A4, A5) : exploration du fichier brut."""
import pandas as pd
from config import charger_params, chemin
from preparation import preparer

p = charger_params()
brut = pd.read_excel(chemin(p["donnees"]["brut"]))
X, y = preparer(brut)

print("=== A3 ===")
n1 = int(y.sum())
print(f"lignes : {brut.shape[0]}  colonnes : {brut.shape[1]}")
print(f"non remboursees : {n1}  soit {100 * n1 / len(y):.2f} %")

print("\n=== A4 ===")
d = brut["DOSAGE1"]
vides = d.isna() | (d.astype(str).str.strip() == "")
num = pd.to_numeric(d, errors="coerce")
non_conv = num.isna()
print(f"DOSAGE1 vides : {int(vides.sum())}")
print(f"DOSAGE1 non convertibles en nombre (vides compris) : {int(non_conv.sum())}")
print(f"  dont non vides : {int((non_conv & ~vides).sum())}")
autres = brut.loc[non_conv & ~vides, ["NOM", "DOSAGE1", "UNITE_DOSAGE1"]]
print("valeurs non numeriques les plus frequentes :")
print(autres["DOSAGE1"].value_counts().head(10).to_string())
print(f"  dont associations 'a / b' : {int(autres['DOSAGE1'].astype(str).str.contains('/').sum())}"
      f"  dont virgule decimale : {int(autres['DOSAGE1'].astype(str).str.contains(',').sum())}")
print("exemples :")
print(autres.drop_duplicates("DOSAGE1").head(8).to_string())
print(f"taux de non-remboursement : dosage converti {100*y[~non_conv].mean():.2f} % "
      f"/ dosage remplace par 0 {100*y[non_conv].mean():.2f} %")

print("\n=== A5 ===")
top = brut["DCI1"].value_counts()
print(f"DCI la plus frequente : {top.index[0]} ({top.iloc[0]} presentations)")
print(top.head(5).to_string())
t = pd.DataFrame({"nb": X["nb_meme_dci"], "y": y})
t["classe_nb"] = pd.cut(t["nb"], [0, 1, 5, 20, 1000], labels=["1", "2-5", "6-20", ">20"])
print("taux de non-remboursement selon nb_meme_dci :")
r = t.groupby("classe_nb", observed=True)["y"].agg(taux_pct="mean", presentations="size")
r["taux_pct"] = (100 * r["taux_pct"]).round(2)
print(r.to_string())
