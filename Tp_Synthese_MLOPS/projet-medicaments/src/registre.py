"""Phase D : versions, alias production / staging, promotion puis retour arrière."""
import mlflow
import pandas as pd
from mlflow import MlflowClient

from config import charger_params, tracking_uri
from donnees import charger_brut, preparer

params = charger_params()
NOM = params["mlflow"]["modele_enregistre"]


def predire(alias, X):
    # Le code de chargement ne dépend que de l'alias, jamais d'un numéro de version.
    modele = mlflow.pyfunc.load_model(f"models:/{NOM}@{alias}")
    return modele.metadata.run_id, modele.predict(X)


def qui_repond(client, alias, X, nom_medicament):
    version = client.get_model_version_by_alias(NOM, alias).version
    run_id, pred = predire(alias, X)
    etiquette = "générique" if pred[0] == 1 else "princeps"
    print(f"  @{alias} -> version {version} (run {run_id[:8]}) : {nom_medicament} prédit {etiquette} ({pred[0]})")


def main():
    mlflow.set_tracking_uri(tracking_uri(params))
    client = MlflowClient()

    print("Versions enregistrées :")
    versions = []
    for v in client.search_model_versions(f"name='{NOM}'"):
        f1 = client.get_run(v.run_id).data.metrics["f1"]
        versions.append((f1, v.version))
        print(f"  version {v.version} | F1 = {f1:.4f} | run {v.run_id[:8]}")
    versions.sort(reverse=True)
    meilleure, candidate = versions[0][1], versions[1][1]

    client.set_registered_model_alias(NOM, "production", meilleure)
    client.set_registered_model_alias(NOM, "staging", candidate)
    client.update_model_version(NOM, meilleure, description=(
        f"Gradient boosting (300 arbres, profondeur 5), F1 générique = {versions[0][0]:.4f} "
        "sur le test 25 % graine 42. Modèle de production."))
    print(f"\nAlias : production -> v{meilleure}, staging -> v{candidate}")

    brut = charger_brut()
    X, _ = preparer(brut)
    i = brut.index[brut["NOM"].str.contains("DOLIPRANE", na=False)][0]
    nom_med = f"{brut.at[i, 'NOM']} ({brut.at[i, 'PRINCEPS_GENERIQUE']})"
    ligne = X.loc[[i]]

    print("\n1) Situation initiale")
    qui_repond(client, "production", ligne, nom_med)

    print("\n2) Promotion : production passe sur la candidate")
    client.set_registered_model_alias(NOM, "production", candidate)
    qui_repond(client, "production", ligne, nom_med)

    print("\n3) Retour arrière : production revient sur la meilleure version")
    client.set_registered_model_alias(NOM, "production", meilleure)
    qui_repond(client, "production", ligne, nom_med)


if __name__ == "__main__":
    main()
