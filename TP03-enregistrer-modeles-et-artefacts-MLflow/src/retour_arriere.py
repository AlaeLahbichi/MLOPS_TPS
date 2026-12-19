# Etape 5 : retour arriere = deplacer l'alias, sans reconstruire ni redeployer
from mlflow import MlflowClient
import mlflow, pandas as pd
mlflow.set_tracking_uri('http://127.0.0.1:5000')
c = MlflowClient()
X = pd.DataFrame([{'montant': 8500.0, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}])   # montant : double (signature)
c.set_registered_model_alias('fraude', 'production', 2)           # on promeut la v2
print('servi :', mlflow.pyfunc.load_model('models:/fraude@production').predict(X),
      '(version', c.get_model_version_by_alias('fraude', 'production').version, ')')
c.set_registered_model_alias('fraude', 'production', 1)           # retour arriere immediat
print('servi :', mlflow.pyfunc.load_model('models:/fraude@production').predict(X),
      '(version', c.get_model_version_by_alias('fraude', 'production').version, ')')
