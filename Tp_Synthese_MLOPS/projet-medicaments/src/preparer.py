"""Étape 1 : XLSX -> data/prepare/train.csv et test.csv"""
from sklearn.model_selection import train_test_split

from config import RACINE, charger_params
from donnees import CIBLE, charger_brut, preparer


def executer(params):
    d = params["donnees"]
    X, y = preparer(charger_brut(RACINE / d["fichier_brut"]), avec_texte=d["avec_texte"])
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=params["decoupage"]["taille_test"], random_state=params["decoupage"]["graine"])
    dossier = RACINE / d["dossier_prepare"]
    dossier.mkdir(parents=True, exist_ok=True)
    X_tr.assign(**{CIBLE: y_tr}).to_csv(dossier / "train.csv", index=False)
    X_te.assign(**{CIBLE: y_te}).to_csv(dossier / "test.csv", index=False)
    print(f"[preparer] {len(X_tr)} lignes d'entraînement, {len(X_te)} lignes de test, {X.shape[1]} variables")
    return {"nb_train": len(X_tr), "nb_test": len(X_te), "nb_variables": X.shape[1]}


if __name__ == "__main__":
    executer(charger_params())
