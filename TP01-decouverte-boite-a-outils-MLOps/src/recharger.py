# Etape 6 : recharge le modele par son ALIAS (ni chemin, ni numero de version)
# montant en float : la signature inferee par autolog declare la colonne en double
import mlflow, pandas as pd
mlflow.set_tracking_uri('http://127.0.0.1:5000')
m = mlflow.pyfunc.load_model('models:/fraude-tp1@production')   # chargement par ALIAS
X = pd.DataFrame([{'montant': 8500.0, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}])
print('prediction :', m.predict(X))
