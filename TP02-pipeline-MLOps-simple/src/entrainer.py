import yaml, numpy as np, pandas as pd, joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import TunedThresholdClassifierCV
p = yaml.safe_load(open('params.yaml'))['entrainement']
tr = pd.read_csv('data/prepare/train.csv')                      # entree : sortie de l'etape 1
X, y = tr.drop(columns='fraude'), tr['fraude']
if p.get('modele', 'rf') == 'rf':                               # modele du TP (par defaut)
    m = RandomForestClassifier(n_estimators=p['n_estimators'],
                               max_depth=p['max_depth'], random_state=42)
else:                                                           # defi 1 : 'logreg_log'
    # la fraude a ete generee a partir de log10(montant) : on donne cette variable au modele,
    # puis on choisit le seuil de decision qui maximise le F1 par validation croisee sur le TRAIN
    log_montant = ColumnTransformer([('log', FunctionTransformer(np.log10), ['montant'])],
                                    remainder='passthrough')
    m = TunedThresholdClassifierCV(
        make_pipeline(log_montant, StandardScaler(), LogisticRegression(max_iter=1000)),
        scoring='f1', cv=5, random_state=42)
m.fit(X, y)
import os; os.makedirs('models', exist_ok=True)                 # defi 4 : dossier absent d'un clone frais
joblib.dump(m, 'models/model.pkl')                              # sortie : l'artefact modele
print('entrainement : modele ecrit dans models/model.pkl')
