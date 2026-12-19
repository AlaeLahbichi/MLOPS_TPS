"""Partie A (Orange) rejouee en script avec la bibliotheque Orange3.

Chaque bloc correspond a un widget du workflow workflows/fraude-tp5.ows. Les learners sont
crees par les widgets eux-memes (hors ecran), donc avec exactement leurs reglages par defaut.
"""
import os, pickle
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from AnyQt.QtWidgets import QApplication
app = QApplication.instance() or QApplication([])
import numpy as np
from Orange.data import Table, Domain, DiscreteVariable, ContinuousVariable
from Orange.evaluation import TestOnTestData, CA, AUC, F1, Precision, Recall
from Orange.preprocess import Normalize
from Orange.widgets.data.owdatasampler import SampleRandomP
from Orange.widgets.model.owlogisticregression import OWLogisticRegression
from Orange.widgets.model.owknn import OWKNNLearner
from Orange.widgets.model.owtree import OWTreeLearner
from Orange.widgets.model.owrandomforest import OWRandomForest
from Orange.widgets.model.owgradientboosting import OWGradientBoosting

# --- File : fraude = cible categorielle, nuit = categorielle ---------------------------------
brut = Table.from_file('data/transactions.csv')
domaine = Domain([ContinuousVariable('montant'), ContinuousVariable('anciennete'),
                  ContinuousVariable('freq_24h'), DiscreteVariable('nuit', values=('0', '1'))],
                 DiscreteVariable('fraude', values=('0', '1')))
data = brut.transform(domaine)
print(f'File : {len(data)} instances, cible = {data.domain.class_var.name} {data.domain.class_var.values}')

# --- Data Sampler : proportion fixe 75 %, replicable, stratifie ------------------------------
idx_test, idx_train = SampleRandomP(0.75, stratified=True, random_state=42)(data)   # RandomSeed du widget = 42
train, test = data[idx_train], data[idx_test]
print(f'Data Sampler : {len(train)} | {len(test)} (fraudes test : {int(test.Y.sum())})')

def learner(widget_cls, **reglages):
    w = widget_cls()
    for k, v in reglages.items():
        setattr(w, k, v)
    w.apply()  # construit le learner avec les reglages du widget
    return w.learner if hasattr(w, 'learner') else w.create_learner()

def test_and_score(learners, titre):
    res = TestOnTestData()(train, test, list(learners.values()))
    cols = {'AUC': AUC(res, target=1), 'CA': CA(res), 'F1': F1(res, target=1),
            'Prec': Precision(res, target=1), 'Recall': Recall(res, target=1)}
    print(f'\n{titre}\n{"Model":22s}' + ''.join(f'{c:>8s}' for c in cols))
    for i, nom in enumerate(learners):
        print(f'{nom:22s}' + ''.join(f'{cols[c][i]:8.3f}' for c in cols))
    return res

# --- Etape 5 : cinq algorithmes, reglages par defaut (RF : Replicable training coche) --------
base = {
    'Logistic Regression': learner(OWLogisticRegression),
    'kNN': learner(OWKNNLearner),
    'Tree': learner(OWTreeLearner),
    'Random Forest': learner(OWRandomForest, use_random_state=True),
    'Gradient Boosting': learner(OWGradientBoosting),
}
test_and_score(base, 'Test and Score (test on test data, target 1) - etape 5')

# --- Etape 6 : Preprocess (Normalize, standardize) -> kNN ; Random Forest a 100 arbres --------
knn_norm = learner(OWKNNLearner, preprocessors=Normalize())   # lien Preprocess -> kNN (standardize)
ameliore = dict(base)
ameliore['kNN'] = knn_norm
ameliore['Random Forest'] = learner(OWRandomForest, use_random_state=True, n_estimators=100)
res = test_and_score(ameliore, 'Test and Score apres amelioration - etape 6')

# --- Confusion Matrix du Gradient Boosting --------------------------------------------------
i = list(ameliore).index('Gradient Boosting')
pred = res.predicted[i].astype(int); vrai = res.actual.astype(int)
cm = np.array([[np.sum((vrai == a) & (pred == p)) for p in (0, 1)] for a in (0, 1)])
print('\nConfusion Matrix (Gradient Boosting)\n          predit 0  predit 1  total')
for a in (0, 1):
    print(f'reel {a}   {cm[a,0]:8d}  {cm[a,1]:8d}  {cm[a].sum():5d}')
print(f'{cm[1,1]} fraudes detectees sur {cm[1].sum()} ; {cm[1,0]} manquees ; {cm[0,1]} fausses alertes')

# --- Save Model : Gradient Boosting entraine sur Data Sample -> models/fraude-gb.pkcls --------
modele = ameliore['Gradient Boosting'](train)
os.makedirs('models', exist_ok=True)
with open('models/fraude-gb.pkcls', 'wb') as f:
    pickle.dump(modele, f)
print(f'models/fraude-gb.pkcls : {os.path.getsize("models/fraude-gb.pkcls") / 1024:.0f} Ko')
