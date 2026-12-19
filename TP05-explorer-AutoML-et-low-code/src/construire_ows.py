"""Genere workflows/fraude-tp5.ows : le workflow Orange de la partie A (widgets, liens et reglages).

Les widgets sont instancies hors ecran, regles comme dans le sujet, puis leurs reglages sont
enregistres dans le fichier .ows. Ouvrir ensuite avec : python -m Orange.canvas workflows/fraude-tp5.ows
"""
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from AnyQt.QtWidgets import QApplication
app = QApplication.instance() or QApplication([])
from Orange.data import DiscreteVariable
from Orange.canvas import config
from orangecanvas.registry import WidgetRegistry
from orangewidget.workflow.discovery import WidgetDiscovery   # decouvre les classes OWBaseWidget
from orangecanvas.scheme import Scheme, SchemeNode, SchemeLink
from orangecanvas.scheme.readwrite import scheme_to_ows_stream
from Orange.widgets.utils.domaineditor import Place
from Orange.widgets.data.owfile import OWFile
from Orange.widgets.data.owdatasampler import OWDataSampler
from Orange.widgets.model.owrandomforest import OWRandomForest
from Orange.widgets.evaluate.owtestandscore import OWTestAndScore
from Orange.widgets.data.owpreprocess import OWPreprocess
from Orange.widgets.model.owsavemodel import OWSaveModel

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ICI, 'data', 'transactions.csv')
reg = WidgetRegistry(); WidgetDiscovery(reg).run(config.widgets_entry_points())

def reglages(w):
    return w.settingsHandler.pack_data(w)

# File : transactions.csv, fraude -> categorical / target, nuit -> categorical
f = OWFile(); f.add_path(CSV); f.source = OWFile.LOCAL_FILE; f.load_data()
for row in f.editor_model.variables:
    if row[0] == 'fraude':
        row[1], row[2] = DiscreteVariable, Place.class_var
    elif row[0] == 'nuit':
        row[1] = DiscreteVariable
f.apply_domain_edit()
# chemin relatif au dossier du workflow (prefixe 'basedir'), pas de chemin absolu du poste
from orangewidget.utils.filedialogs import RecentPath
f.recent_paths[0] = RecentPath('data/transactions.csv', 'basedir', '../data/transactions.csv')
if hasattr(f, 'active_path'):
    f.active_path = f.recent_paths[0]
f.storeSpecificSettings(); f.settingsHandler.update_defaults(f)
p_file = reglages(f)
ctx = [c.values.get('variables') for c in p_file.get('context_settings', [])]
print('File, contexte enregistre :', ctx)

# Data Sampler : proportion fixe 75 %, replicable, stratifie
s = OWDataSampler(); s.sampling_type = s.FixedProportion; s.sampleSizePercentage = 75
s.use_seed = True; s.stratify = True; p_sampler = reglages(s)
# Random Forest : 100 arbres, Replicable training
rf = OWRandomForest(); rf.n_estimators = 100; rf.use_random_state = True; p_rf = reglages(rf)
# Test and Score : Test on test data
# Test and Score : Test on test data, Evaluation results for target = 1 (reglage lie au domaine :
# on fournit donc les donnees au widget pour ouvrir son contexte avant de choisir la classe)
from Orange.data import Table, Domain, ContinuousVariable
dom = Domain([ContinuousVariable('montant'), ContinuousVariable('anciennete'),
              ContinuousVariable('freq_24h'), DiscreteVariable('nuit', values=('0', '1'))],
             DiscreteVariable('fraude', values=('0', '1')))
donnees = Table.from_file(CSV).transform(dom)
ts = OWTestAndScore(); ts.resampling = ts.TestOnTest
ts.set_train_data(donnees); ts.set_test_data(donnees); ts.handleNewSignals()
ts.class_selection = '1'; ts.storeSpecificSettings(); p_ts = reglages(ts)
# Preprocess : Normalize Features, Standardize to mu=0, sigma2=1
pp = OWPreprocess()   # Scale.NormalizeBySD = 2 : 'Standardize to mu=0, sigma2=1'
pp.storedsettings = {'name': '', 'preprocessors': [('orange.preprocess.scale', {'method': 2})]}
p_pp = reglages(pp)
# Save Model : models/fraude-gb.pkcls
sm = OWSaveModel(); sm.stored_path = '../models'; sm.stored_name = 'fraude-gb.pkcls'; p_sm = reglages(sm)

scheme = Scheme(title='fraude-tp5', description='TP 5 - partie A : detection de fraude dans Orange')
def noeud(qualified, x, y, titre=None, props=None):
    n = SchemeNode(reg.widget(qualified), title=titre, position=(x, y))
    if props: n.properties = props
    scheme.add_node(n); return n
def lien(a, sortie, b, entree):
    scheme.add_link(SchemeLink(a, sortie, b, entree))

W = 'Orange.widgets.'
file_ = noeud(W + 'data.owfile.OWFile', 50, 250, 'File', p_file)
table = noeud(W + 'data.owtable.OWTable', 200, 400, 'Data Table')
samp = noeud(W + 'data.owdatasampler.OWDataSampler', 200, 250, 'Data Sampler', p_sampler)
test = noeud(W + 'evaluate.owtestandscore.OWTestAndScore', 600, 250, 'Test and Score', p_ts)
lr = noeud(W + 'model.owlogisticregression.OWLogisticRegression', 450, 50, 'Logistic Regression')
prep = noeud(W + 'data.owpreprocess.OWPreprocess', 300, 120, 'Preprocess', p_pp)
knn = noeud(W + 'model.owknn.OWKNNLearner', 450, 130, 'kNN')
tree = noeud(W + 'model.owtree.OWTreeLearner', 450, 330, 'Tree')
rfn = noeud(W + 'model.owrandomforest.OWRandomForest', 450, 400, 'Random Forest', p_rf)
gb = noeud(W + 'model.owgradientboosting.OWGradientBoosting', 450, 480, 'Gradient Boosting')
cm = noeud(W + 'evaluate.owconfusionmatrix.OWConfusionMatrix', 800, 180, 'Confusion Matrix')
roc = noeud(W + 'evaluate.owrocanalysis.OWROCAnalysis', 800, 300, 'ROC Analysis')
pred = noeud(W + 'evaluate.owpredictions.OWPredictions', 800, 450, 'Predictions')
save = noeud(W + 'model.owsavemodel.OWSaveModel', 600, 560, 'Save Model', p_sm)

lien(file_, 'Data', samp, 'Data'); lien(file_, 'Data', table, 'Data')
lien(samp, 'Data Sample', test, 'Data'); lien(samp, 'Remaining Data', test, 'Test Data')
for l in (lr, knn, tree, rfn, gb):
    lien(l, 'Learner', test, 'Learner')
lien(prep, 'Preprocessor', knn, 'Preprocessor')
lien(test, 'Evaluation Results', cm, 'Evaluation Results')
lien(test, 'Evaluation Results', roc, 'Evaluation Results')
lien(samp, 'Data Sample', gb, 'Data'); lien(gb, 'Model', save, 'Model')
lien(gb, 'Model', pred, 'Predictors'); lien(samp, 'Remaining Data', pred, 'Data')

os.makedirs(os.path.join(ICI, 'workflows'), exist_ok=True)
with open(os.path.join(ICI, 'workflows', 'fraude-tp5.ows'), 'wb') as out:
    scheme_to_ows_stream(scheme, out, pretty=True, pickle_fallback=True)
print('workflows/fraude-tp5.ows ecrit :', len(scheme.nodes), 'widgets,', len(scheme.links), 'liens')
