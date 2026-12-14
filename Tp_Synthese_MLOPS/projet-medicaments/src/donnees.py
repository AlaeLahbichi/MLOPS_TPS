"""Chargement du référentiel CNOPS et fonction unique de préparation."""
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
FICHIER_BRUT = RACINE / "data" / "brut" / "ref-des-medicaments-cnops-2014.xlsx"
TAILLE_ATTENDUE = 530_243
MD5_ATTENDU = "68a57c72d5eeb4c5256fba3322393d32"

CIBLE = "GENERIQUE"
VARIABLES_ORIGINE = ["PPV", "PH", "PRIX_BR", "TAUX_REMB", "DOSAGE"]
VARIABLES_CONSTRUITES = ["DOSAGE_MANQUANT", "LOG_PPV", "RATIO_PH_PPV",
                         "NB_PRESENTATIONS_DCI", "NB_NOMS_DCI", "PRIX_RELATIF_DCI"]
VARIABLES = VARIABLES_ORIGINE + VARIABLES_CONSTRUITES
VARIABLES_TEXTE = ["FORME_COMPRIME"]

TAGS_DONNEES = {
    "dataset": "referentiel-des-medicaments-cnops-2014",
    "source": "https://data.gov.ma/data/dataset/referentiel-des-medicaments",
}


def md5(chemin):
    h = hashlib.md5()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 16), b""):
            h.update(bloc)
    return h.hexdigest()


def charger_brut(chemin=FICHIER_BRUT):
    return pd.read_excel(chemin, engine="openpyxl")


def _premier_nombre(texte):
    # « 600 / 5 » -> 600.0 ; illisible -> NaN
    s = pd.Series(texte, dtype="string").str.split("/").str[0]
    s = s.str.replace(",", ".", regex=False).str.strip()
    return pd.to_numeric(s, errors="coerce")


def _division(a, b, defaut):
    return np.where(b > 0, a / b.where(b > 0, 1.0), defaut)


def preparer(brut, avec_texte=False):
    """Tableau brut -> (X en float64, y en int64 avec 1 = générique)."""
    df = brut.copy()
    x = pd.DataFrame(index=df.index)

    x["PPV"] = df["PPV"].astype(float)
    x["PH"] = df["PH"].astype(float)
    x["PRIX_BR"] = df["PRIX_BR"].astype(float)
    taux = df["TAUX_REMBOURSEMENT"].astype(str).str.replace("%", "", regex=False).str.strip()
    x["TAUX_REMB"] = pd.to_numeric(taux, errors="coerce").fillna(0.0) / 100.0
    dosage = _premier_nombre(df["DOSAGE1"])
    x["DOSAGE_MANQUANT"] = dosage.isna().astype(float)
    x["DOSAGE"] = dosage.fillna(0.0)

    x["LOG_PPV"] = np.log1p(x["PPV"])
    x["RATIO_PH_PPV"] = _division(x["PH"], x["PPV"], 0.0)

    # Variables par molécule : un générique n'existe que si la molécule est copiée.
    dci = df["DCI1"].astype(str).str.strip().str.upper()
    x["NB_PRESENTATIONS_DCI"] = dci.map(dci.value_counts())
    x["NB_NOMS_DCI"] = df.groupby(dci)["NOM"].transform("nunique")
    x["PRIX_RELATIF_DCI"] = _division(x["PPV"], x["PPV"].groupby(dci).transform("median"), 1.0)

    colonnes = list(VARIABLES)
    if avec_texte:
        x["FORME_COMPRIME"] = df["FORME"].astype(str).str.upper().str.contains("COMPRIME").astype(float)
        colonnes += VARIABLES_TEXTE

    y = (df["PRINCEPS_GENERIQUE"].astype(str).str.strip().str.upper() == "G").astype("int64")
    return x[colonnes].astype("float64"), y.rename(CIBLE)
