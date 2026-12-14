"""B3 : version 2 des donnees = le meme fichier sans les presentations dont le PPV vaut 0."""
import pandas as pd
from config import charger_params, chemin

p = charger_params()
f = chemin(p["donnees"]["brut"])
brut = pd.read_excel(f)
v2 = brut[pd.to_numeric(brut["PPV"], errors="coerce") != 0]
v2.to_excel(f, index=False)
print(f"v1 : {len(brut)} lignes  ->  v2 : {len(v2)} lignes ({len(brut) - len(v2)} presentations a PPV = 0 retirees)")
