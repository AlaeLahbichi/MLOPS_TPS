import yaml, joblib, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
p = yaml.safe_load(open('params.yaml'))['train']
df = pd.read_csv('data/transactions.csv')
X, y = df.drop(columns='fraude'), df['fraude']
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)   # decoupage des TP 1 a 6
m = RandomForestClassifier(n_estimators=p['n_estimators'], max_depth=p['max_depth'],
                           class_weight=p['class_weight'],
                           random_state=p['random_state'], n_jobs=-1).fit(Xtr, ytr)
joblib.dump(m, 'models/model.pkl')
print('modele entraine :', p)
