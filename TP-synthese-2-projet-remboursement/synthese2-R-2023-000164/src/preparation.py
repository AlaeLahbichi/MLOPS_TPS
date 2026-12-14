"""Preparation imposee : UNE seule fonction, reutilisee par tous les scripts,
le pipeline, le flux Prefect et l'explication."""
import pandas as pd

CIBLE = "non_rembourse"
VARIABLES = ["ppv", "ph", "prix_br", "ecart_br", "dosage",
             "generique", "nb_meme_dci", "injectable", "comprime"]  # 9 variables, dans cet ordre


def preparer(brut: pd.DataFrame):
    """Recoit le referentiel brut (colonnes du portail), renvoie (X, y).
    y vaut None si la colonne TAUX_REMBOURSEMENT est absente (prediction)."""
    df = brut.copy()
    forme = df["FORME"].fillna("").astype(str).str.upper()
    X = pd.DataFrame(index=df.index)
    X["ppv"] = pd.to_numeric(df["PPV"], errors="coerce").fillna(0)
    X["ph"] = pd.to_numeric(df["PH"], errors="coerce").fillna(0)
    X["prix_br"] = pd.to_numeric(df["PRIX_BR"], errors="coerce").fillna(0)
    X["ecart_br"] = X["ppv"] - X["prix_br"]
    X["dosage"] = pd.to_numeric(df["DOSAGE1"], errors="coerce").fillna(0)   # 0 si vide ou non numerique
    X["generique"] = (df["PRINCEPS_GENERIQUE"].astype(str).str.strip().str.upper() == "G").astype(int)
    X["nb_meme_dci"] = df.groupby("DCI1", dropna=False)["DCI1"].transform("size").astype(int)
    X["injectable"] = forme.str.contains("INJECT", regex=False).astype(int)
    X["comprime"] = forme.str.startswith("COMPRIME").astype(int)
    X = X[VARIABLES]

    y = None
    if "TAUX_REMBOURSEMENT" in df.columns:   # le taux ne sert QU'A construire la cible
        taux = df["TAUX_REMBOURSEMENT"].astype(str).str.replace(" ", "", regex=False)
        y = (taux == "0%").astype(int).rename(CIBLE)
    return X, y
