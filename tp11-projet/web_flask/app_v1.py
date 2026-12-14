# VERSION 1 (etape 4) conservee pour la demonstration : AUCUN controle de bornes.
# Lancement : flask --app web_flask/app_v1 run --port 5002   (la version 2 est app.py)
import joblib
import pandas as pd
from flask import Flask, render_template, request

from scenarios import tirer_cas                        # formulaire pre-rempli au hasard

app = Flask(__name__)
modele = joblib.load("api/models/model.pkl")           # le modele vit DANS l'application web
CHAMPS = ["montant", "anciennete", "freq_24h", "nuit"]


@app.route("/", methods=["GET", "POST"])
def verifier():
    resultat = erreur = None
    if request.method == "POST":                       # le formulaire vient d'etre envoye
        try:
            donnees = {c: float(request.form[c]) for c in CHAMPS}
        except ValueError:                             # seule verification : est-ce un nombre ?
            erreur = "Tous les champs doivent etre des nombres."
        else:
            p = float(modele.predict_proba(pd.DataFrame([donnees]))[0, 1])
            resultat = {"fraude": p > 0.5, "probabilite": round(p, 4)}
    cas, valeurs = (None, request.form) if request.method == "POST" else tirer_cas()
    return render_template("verifier.html", resultat=resultat, erreur=erreur, valeurs=valeurs,
                           cas=cas, version="version 1 : sans bornes")
