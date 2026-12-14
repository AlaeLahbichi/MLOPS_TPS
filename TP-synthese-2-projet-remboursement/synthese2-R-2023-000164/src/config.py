"""Lecture unique des reglages : aucune valeur reglable n'est ecrite en dur dans les scripts."""
import os
import yaml

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def charger_params(chemin=None):
    with open(chemin or os.path.join(RACINE, "params.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def chemin(rel):
    """Chemin absolu a partir de la racine du projet (les scripts marchent d'ou qu'on les lance)."""
    return os.path.join(RACINE, rel)
