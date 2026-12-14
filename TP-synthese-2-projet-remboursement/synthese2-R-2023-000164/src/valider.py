"""Etape 'valider' (B7) : refuse un fichier brut non conforme avant toute preparation.
Usage : python src/valider.py [chemin_du_fichier]  (par defaut celui de params.yaml)"""
import sys
import pandas as pd
from config import charger_params, chemin

p = charger_params()
v = p["validation"]
f = sys.argv[1] if len(sys.argv) > 1 else chemin(p["donnees"]["brut"])
df = pd.read_excel(f)
erreurs = []

# regle 1 : toutes les colonnes attendues sont presentes
manquantes = [c for c in v["colonnes"] if c not in df.columns]
if manquantes:
    erreurs.append(f"colonnes manquantes : {manquantes}")
else:
    # regle 2 : les prix sont numeriques et jamais negatifs
    for c in ["PPV", "PH", "PRIX_BR"]:
        x = pd.to_numeric(df[c], errors="coerce")
        if x.isna().any() or (x < 0).any():
            erreurs.append(f"{c} : {int(x.isna().sum())} valeurs non numeriques, {int((x < 0).sum())} negatives")
    # regle 3 : valeurs autorisees pour le taux et le statut princeps / generique
    taux = set(df["TAUX_REMBOURSEMENT"].dropna().astype(str).str.replace(" ", "")) - set(v["taux_autorises"])
    if taux:
        erreurs.append(f"TAUX_REMBOURSEMENT inattendus : {sorted(taux)}")
    pg = set(df["PRINCEPS_GENERIQUE"].dropna().astype(str)) - {"P", "G"}
    if pg:
        erreurs.append(f"PRINCEPS_GENERIQUE inattendus : {sorted(pg)}")
    # regle 4 : nombre minimal de lignes et code unique
    if len(df) < v["lignes_min"]:
        erreurs.append(f"seulement {len(df)} lignes (< {v['lignes_min']})")
    if df["CODE"].duplicated().any():
        erreurs.append(f"{int(df['CODE'].duplicated().sum())} CODE en double")

if erreurs:
    print("DONNEES REFUSEES :", f)
    for e in erreurs:
        print("  -", e)
    sys.exit(1)
print(f"donnees valides : {len(df)} lignes, {df.shape[1]} colonnes")
if len(sys.argv) == 1:   # appel par le pipeline : trace de la validation, dont depend 'preparer'
    import json
    with open(chemin("reports/validation.json"), "w") as fo:
        json.dump({"fichier": p["donnees"]["brut"], "lignes": len(df), "colonnes": int(df.shape[1]),
                   "statut": "valide"}, fo, indent=2)
