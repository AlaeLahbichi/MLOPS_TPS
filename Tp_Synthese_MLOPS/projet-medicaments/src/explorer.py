"""Phase A : exploration du fichier brut."""
import platform

import mlflow
import openpyxl
import pandas as pd
import sklearn

from donnees import FICHIER_BRUT, MD5_ATTENDU, TAILLE_ATTENDUE, charger_brut, md5


def titre(t):
    print(f"\n=== {t} " + "=" * max(0, 60 - len(t)))


def main():
    titre("Vérification du fichier")
    taille, empreinte = FICHIER_BRUT.stat().st_size, md5(FICHIER_BRUT)
    print(f"Fichier : {FICHIER_BRUT.name}")
    print(f"Taille  : {taille} octets (attendu {TAILLE_ATTENDUE}) -> {'OK' if taille == TAILLE_ATTENDUE else 'ECART'}")
    print(f"MD5     : {empreinte} -> {'OK' if empreinte == MD5_ATTENDU else 'ECART'}")

    titre("Versions")
    print(f"Python {platform.python_version()} | pandas {pd.__version__} | openpyxl {openpyxl.__version__} "
          f"| scikit-learn {sklearn.__version__} | mlflow {mlflow.__version__}")

    df = charger_brut()
    titre("Dimensions")
    print(f"{df.shape[0]} lignes x {df.shape[1]} colonnes")
    titre("Colonnes")
    print(df.dtypes.to_string())
    titre("Valeurs manquantes par colonne")
    print(df.isna().sum().to_string())
    titre("Répartition de la cible (PRINCEPS_GENERIQUE)")
    print(df["PRINCEPS_GENERIQUE"].value_counts().to_string())
    titre("Répartition des taux de remboursement")
    print(df["TAUX_REMBOURSEMENT"].value_counts().to_string())
    titre("Statistiques du prix public (PPV, DH)")
    print(df["PPV"].describe().round(2).to_string())
    print(f"médiane  {df['PPV'].median():.2f}")
    print(f"PPV nuls {(df['PPV'] == 0).sum()} | PH nuls {(df['PH'] == 0).sum()} | PRIX_BR nuls {(df['PRIX_BR'] == 0).sum()}")
    titre("Molécules")
    print(f"{df['DCI1'].nunique()} molécules (DCI1) différentes")
    titre("Dosages non numériques")
    s = df["DOSAGE1"].dropna().astype(str)
    non_num = s[pd.to_numeric(s.str.replace(',', '.'), errors="coerce").isna()]
    print(f"{len(non_num)} dosages non numériques, exemples : {non_num.unique()[:8].tolist()}")
    titre("Doublons (même nom, molécule, dosage, forme, présentation, prix)")
    cles = ["NOM", "DCI1", "DOSAGE1", "FORME", "PRESENTATION", "PPV"]
    print(f"{df.duplicated(subset=cles).sum()} lignes en double hors code-barres")


if __name__ == "__main__":
    main()
