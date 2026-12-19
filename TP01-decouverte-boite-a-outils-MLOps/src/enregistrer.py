# Etape 5 : enregistre la meilleure execution (F1 max) dans le registre et pose l'alias production
import mlflow
from mlflow import MlflowClient
mlflow.set_tracking_uri('http://127.0.0.1:5000')
runs = mlflow.search_runs(experiment_names=['tp1-decouverte'], order_by=['metrics.f1_test DESC'])
RUN_ID = runs.iloc[0].run_id            # equivalent du Run ID copie depuis l'interface
print('meilleure execution :', runs.iloc[0]['tags.mlflow.runName'], RUN_ID, round(runs.iloc[0]['metrics.f1_test'], 4))
mv = mlflow.register_model(f'runs:/{RUN_ID}/model', 'fraude-tp1')
MlflowClient().set_registered_model_alias('fraude-tp1', 'production', mv.version)
print('version', mv.version, 'promue en production')
