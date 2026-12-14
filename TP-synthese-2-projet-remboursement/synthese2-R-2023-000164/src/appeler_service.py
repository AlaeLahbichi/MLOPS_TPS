"""Phase C (C6) et D (D4) : interroge les services de prediction.
Usage : python src/appeler_service.py requetes [port]   -> requete valide + requete sans 'dosage'
        python src/appeler_service.py latence          -> latence mediane des deux services sur N requetes
Les services ecoutent sur la boucle locale IPv6 [::1] (le port 8000 IPv4 est deja pris sur cette machine)."""
import json
import statistics
import sys
import time
import urllib.error
import urllib.request
from commun import medicament_personnel, p

HOTE = "http://[::1]"


def envoyer(port, lignes):
    corps = json.dumps({"dataframe_split": {"columns": list(lignes[0].keys()),
                                            "data": [list(l.values()) for l in lignes]}}).encode()
    req = urllib.request.Request(f"{HOTE}:{port}/invocations", data=corps,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


ligne, X, _ = medicament_personnel()
valide = {k: (float(v) if k in ("ppv", "ph", "prix_br", "ecart_br", "dosage") else int(v))
          for k, v in X.iloc[0].items()}
action = sys.argv[1] if len(sys.argv) > 1 else "requetes"

if action == "requetes":
    port = int(sys.argv[2]) if len(sys.argv) > 2 else p["mlflow"]["port_rf"]
    print(f"medicament personnel : {ligne['NOM']} (CODE {ligne['CODE']})")
    print(f"1) requete valide -> POST {HOTE}:{port}/invocations\n   {valide}")
    code, rep = envoyer(port, [valide])
    print(f"   code HTTP {code} : {rep}")
    sans = {k: v for k, v in valide.items() if k != "dosage"}
    print(f"2) requete sans la variable 'dosage'\n   {sans}")
    code, rep = envoyer(port, [sans])
    print(f"   code HTTP {code} : {rep[:400]}")
else:
    n = p["automl"]["requetes_latence"]
    for nom, port in [(p["mlflow"]["modele_rf"], p["mlflow"]["port_rf"]),
                      (p["mlflow"]["modele_automl"], p["mlflow"]["port_automl"])]:
        envoyer(port, [valide])                       # requete de chauffe, non comptee
        durees = []
        for _ in range(n):
            t0 = time.perf_counter()
            code, rep = envoyer(port, [valide])
            durees.append(1000 * (time.perf_counter() - t0))
        print(f"{nom:22s} port {port} : {n} requetes, mediane {statistics.median(durees):.2f} ms, "
              f"min {min(durees):.2f} ms, max {max(durees):.2f} ms, reponse {rep}")
