"""Phase D : requête valide (un générique, un princeps) puis requête invalide sur /invocations."""
import json
import sys

import requests

from donnees import charger_brut, preparer

URL = "http://127.0.0.1:8000/invocations"
NOMS = sys.argv[1:] or ["ZADRYL", "VIVALAN"]


def envoyer(titre, corps):
    print(f"\n--- {titre}")
    print("corps :", json.dumps(corps)[:400])
    r = requests.post(URL, json=corps, timeout=30)
    print(f"HTTP {r.status_code} -> {r.text[:600]}")


def main():
    brut = charger_brut()
    X, _ = preparer(brut)
    lignes = [brut.index[brut["NOM"] == nom][0] for nom in NOMS]
    for i in lignes:
        print(f"{brut.at[i, 'NOM']:<12} DCI={brut.at[i, 'DCI1']:<12} réel={brut.at[i, 'PRINCEPS_GENERIQUE']}")
    valide = {"dataframe_split": X.loc[lignes].to_dict(orient="split", index=False)}
    envoyer("Requête valide", valide)

    invalide = {"dataframe_split": {"columns": ["PPV", "PH", "PRIX_BR"],
                                    "data": [[31.9, "dix-neuf", 31.9]]}}
    envoyer("Requête invalide (colonnes manquantes, texte au lieu d'un nombre)", invalide)


if __name__ == "__main__":
    main()
