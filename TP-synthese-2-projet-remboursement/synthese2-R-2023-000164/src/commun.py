"""Outils partages des phases C a F : versions des donnees, decoupage impose, medicament personnel."""
import io
import dvc.api
import pandas as pd
from sklearn.model_selection import train_test_split
from config import charger_params, chemin
from preparation import preparer

p = charger_params()
G = p["etudiant"]["graine"]
ETIQUETTES = {"v1": "donnees-v1", "v2": "donnees-v2"}


def charger_brut(version=None):
    """Referentiel brut. version=None : fichier du dossier de travail ; 'v1' / 'v2' : version etiquetee (DVC)."""
    rel = p["donnees"]["brut"]
    if version is None:
        return pd.read_excel(chemin(rel))
    contenu = dvc.api.read(rel, repo=chemin(""), rev=ETIQUETTES[version], mode="rb")
    return pd.read_excel(io.BytesIO(contenu))


def decouper(X, y):
    """Decoupage impose : 25 % de test, stratifie sur la cible, graine G."""
    return train_test_split(X, y, test_size=p["decoupage"]["taille_test"], stratify=y, random_state=G)


def donnees(version=None):
    brut = charger_brut(version)
    X, y = preparer(brut)
    return (brut, X, y) + tuple(decouper(X, y))


def medicament_personnel():
    """Parmi les presentations non remboursees du fichier v1, dans l'ordre du fichier, celle de rang G mod 1977."""
    brut = charger_brut("v1")
    X, y = preparer(brut)
    rang = G % p["personnel"]["nb_non_rembourses"]
    idx = y[y == 1].index[rang]
    return brut.loc[idx], X.loc[[idx]], rang
