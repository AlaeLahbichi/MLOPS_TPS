import json, joblib, pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, precision_score, recall_score
df = pd.read_csv('data/transactions.csv')
X, y = df.drop(columns='fraude'), df['fraude']
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
pred = joblib.load('models/model.pkl').predict(Xte)
mets = {'f1': round(f1_score(yte, pred), 4),
        'precision': round(precision_score(yte, pred, zero_division=0), 4),
        'recall': round(recall_score(yte, pred), 4)}
json.dump(mets, open('reports/metrics.json', 'w'), indent=2)
print('metriques :', mets)
