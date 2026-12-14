"""Cas de test tires au hasard pour pre-remplir le formulaire a chaque actualisation.
(Pas de cas texte : le champ HTML de Django est de type nombre.)"""
import random

CAS_FIXES = [
    ("Mme Benali (reference)", {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": True}),
    ("Transaction normale", {"montant": 250, "anciennete": 84, "freq_24h": 1, "nuit": False}),
    ("Fraude evidente", {"montant": 12000, "anciennete": 2, "freq_24h": 15, "nuit": True}),
    ("Montant negatif (hors bornes)", {"montant": -5, "anciennete": 30, "freq_24h": 4, "nuit": True}),
    ("Anciennete hors bornes", {"montant": 900, "anciennete": 700, "freq_24h": 2, "nuit": False}),
]


def cas_aleatoire():
    return ("Valeurs aleatoires", {
        "montant": round(random.uniform(10, 20000), 2),
        "anciennete": random.randint(0, 240),
        "freq_24h": random.randint(0, 25),
        "nuit": random.random() < 0.5,
    })


def tirer_cas():
    """Renvoie (nom du cas, valeurs) : un cas fixe ou des valeurs aleatoires, une fois sur deux."""
    return random.choice(CAS_FIXES) if random.random() < 0.5 else cas_aleatoire()
