"""Recharge workflows/fraude-tp5.ows dans un moteur Orange hors ecran, execute le workflow et affiche
ce que montrent les widgets (cible du File, partage du Data Sampler, scores de Test and Score)."""
import os, time
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from AnyQt.QtWidgets import QApplication
app = QApplication.instance() or QApplication([])
from Orange.canvas import config
from orangecanvas.registry import WidgetRegistry
from orangewidget.workflow.discovery import WidgetDiscovery
from orangewidget.workflow.widgetsscheme import WidgetsScheme
from orangecanvas.scheme.readwrite import scheme_load
reg = WidgetRegistry(); WidgetDiscovery(reg).run(config.widgets_entry_points())
scheme = WidgetsScheme()
scheme.set_runtime_env('basedir', os.path.abspath('workflows'))   # comme l'interface
with open('workflows/fraude-tp5.ows', 'rb') as f:
    scheme_load(scheme, f, registry=reg, pickle_fallback=True)   # comme l interface : unpickler restreint
w = {n.title: scheme.widget_for_node(n) for n in scheme.nodes}
ts = w['Test and Score']
def remplie():
    m = ts.score_table.model
    return m.rowCount() == 5 and all(m.index(r, m.columnCount() - 1).data() not in (None, '')
                                     for r in range(5))
fin = time.time() + 120
while time.time() < fin and not remplie():     # laisse le workflow s'executer
    app.processEvents(); time.sleep(0.05)
for _ in range(40): app.processEvents(); time.sleep(0.05)
d = w['File'].editor_model.variables
print('File :', [(v[0], v[1].__name__, ['feature', 'target', 'meta', 'skip'][v[2]]) for v in d])
s = w['Data Sampler']
print('Data Sampler :', s.sampleSizePercentage, '% | replicable', s.use_seed, '| stratifie', s.stratify)
print('Test and Score : resampling =', ts.resampling, '(TestOnTest =', ts.TestOnTest, ') | target =', ts.class_selection)
model = ts.score_table.model
print(' | '.join(model.headerData(c, 1) or '' for c in range(model.columnCount())))
for r in range(model.rowCount()):
    print(' | '.join(str(model.index(r, c).data() or '') for c in range(model.columnCount())))
