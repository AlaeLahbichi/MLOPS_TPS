import sys, mlflow
from mlflow import MlflowClient
nom = sys.argv[1]                                     # fraude-h2o ou fraude-flaml
mlflow.set_tracking_uri('http://127.0.0.1:5000')
c = MlflowClient()
v = max(int(m.version) for m in c.search_model_versions(f"name='{nom}'"))
c.set_registered_model_alias(nom, 'production', v)    # derniere version
print('version', v, 'promue')
