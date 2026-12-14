import os
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent


def charger_params(chemin=RACINE / "params.yaml"):
    with open(chemin, encoding="utf-8") as f:
        return yaml.safe_load(f)


def tracking_uri(params):
    return os.environ.get("MLFLOW_TRACKING_URI", params["mlflow"]["tracking_uri"])


def resoudre_reglage(params, reglage):
    algo = params.get("reglages", {}).get(reglage, reglage)
    return algo, params["hyperparametres"].get(reglage, {})
