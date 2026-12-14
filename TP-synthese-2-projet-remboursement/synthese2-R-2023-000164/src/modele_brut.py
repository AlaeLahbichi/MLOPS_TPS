"""Phase C (C7) : solution proposee. Un modele MLflow 'pyfunc' qui accepte les colonnes BRUTES du referentiel
et applique lui-meme preparer() ; nb_meme_dci est lu dans une table de comptage figee a l'entrainement
(un medicament dont la DCI est inconnue compte pour 1 : lui-meme)."""
import os
import mlflow
import pandas as pd
from mlflow.models import infer_signature
from commun import charger_brut, medicament_personnel, p
from preparation import preparer

COLONNES_BRUTES = ["PPV", "PH", "PRIX_BR", "DOSAGE1", "PRINCEPS_GENERIQUE", "DCI1", "FORME"]


class ModeleBrut(mlflow.pyfunc.PythonModel):
    def load_context(self, context):
        import json
        self.modele = mlflow.sklearn.load_model(context.artifacts["foret"])
        with open(context.artifacts["comptes_dci"]) as f:
            self.comptes = json.load(f)

    def predict(self, context, brut):
        X, _ = preparer(brut)                                               # meme fonction qu'a l'entrainement
        X["nb_meme_dci"] = brut["DCI1"].map(self.comptes).fillna(1).astype(int)   # comptage du referentiel
        return self.modele.predict_proba(X)[:, 1]


if __name__ == "__main__":
    import json
    import tempfile
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", p["mlflow"]["uri"]))
    mlflow.set_experiment(p["mlflow"]["experience"])
    ref = charger_brut("v1")
    d = tempfile.mkdtemp()
    with open(os.path.join(d, "comptes_dci.json"), "w") as f:
        json.dump(ref["DCI1"].value_counts().to_dict(), f)
    ligne, _, _ = medicament_personnel()
    exemple = pd.DataFrame([ligne[COLONNES_BRUTES]])
    nouveau = exemple.assign(DCI1="MOLECULE NOUVELLE", NOM="MEDICAMENT NOUVEAU")
    with mlflow.start_run(run_name="C7-modele-colonnes-brutes"):
        info = mlflow.pyfunc.log_model(
            name="modele_brut", python_model=ModeleBrut(), code_paths=["src"],
            artifacts={"foret": "models:/remboursement-rf/1", "comptes_dci": os.path.join(d, "comptes_dci.json")},
            input_example=exemple, signature=infer_signature(exemple, [0.5]))
    m = mlflow.pyfunc.load_model(info.model_uri)
    print("entree = 7 colonnes du referentiel :", COLONNES_BRUTES)
    print(f"STRATTERA 18 MG (DCI connue, nb_meme_dci = 10) : probabilite {m.predict(exemple)[0]:.4f}")
    print(f"meme medicament avec une DCI nouvelle (nb_meme_dci = 1) : probabilite {m.predict(nouveau)[0]:.4f}")
