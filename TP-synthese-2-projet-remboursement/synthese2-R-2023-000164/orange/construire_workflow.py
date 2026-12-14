"""Phase D (D5, D6) et F (F11) : construit le workflow Orange directement sur le fichier XLSX brut,
l'execute widget par widget, enregistre orange/workflow_remboursement.ows et une image de chaque widget.

Environnement : Orange3 3.41 + Orange3-Explain (venv separe, PyQt6).
Lancement      : QT_QPA_PLATFORM=offscreen python orange/construire_workflow.py
Le fichier .ows produit s'ouvre ensuite normalement dans Orange (orange-canvas orange/workflow_remboursement.ows)."""
import os
import sys
import time

from AnyQt.QtWidgets import QApplication

app = QApplication(sys.argv)

from Orange.canvas import config
from orangecanvas.registry import WidgetRegistry
from orangecanvas.scheme import SchemeNode, SchemeLink
from orangecanvas.document.schemeedit import SchemeEditWidget
from orangewidget.workflow.discovery import WidgetDiscovery
from orangewidget.workflow.widgetsscheme import WidgetsScheme
from Orange.widgets.data.owfeatureconstructor import DiscreteDescriptor
from Orange.evaluation import scoring

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRUT = os.path.join(RACINE, "data/brut/ref-des-medicaments-cnops-2014.xlsx")
SORTIE = os.path.join(RACINE, "orange")
CAPTURES = os.path.join(RACINE, "reports/captures")
MEDICAMENT = "STRATTERA 18 MG"          # medicament personnel (rang G mod 1977, G = 164)

cfg = config.Config()
cfg.init()
reg = WidgetRegistry()
WidgetDiscovery(reg).run(cfg.widgets_entry_points())
scheme = WidgetsScheme()
# creation immediate des widgets (sinon ils ne sont crees qu'a l'ouverture et ne recoivent pas les donnees)
scheme.widget_manager.set_creation_policy(scheme.widget_manager.Immediate)
scheme.title = "Remboursement R-2023-000164 (G = 164)"
scheme.description = "D5/D6 : RF, regression logistique, Naive Bayes sur le fichier brut ; F11 : Explain Prediction"


def noeud(nom, x, y, titre=None):
    desc = [w for w in reg.widgets() if w.name == nom][0]
    n = SchemeNode(desc, title=titre or nom, position=(x, y))
    scheme.add_node(n)
    return n


def lien(a, sortie, b, entree):
    o = [c for c in a.description.outputs if c.name == sortie][0]
    i = [c for c in b.description.inputs if c.name == entree][0]
    scheme.add_link(SchemeLink(a, o, b, i))


def attendre(secondes=2.0):
    fin = time.time() + secondes
    while time.time() < fin:
        app.processEvents()
        time.sleep(0.02)


def widget(n):
    return scheme.widget_manager.widget_for_node(n)


def valider(w):
    c = getattr(w, "commit", None)
    if c is None:
        return
    c.now() if hasattr(c, "now") else c()


fichier = noeud("File", 0, 200, "Fichier brut CNOPS")
formule = noeud("Formula", 160, 200, "Cible non_rembourse")
colonnes = noeud("Select Columns", 320, 200, "Roles des colonnes")
echant = noeud("Data Sampler", 480, 200, "Echantillon 75 %")
rf = noeud("Random Forest", 700, 40, "Foret aleatoire")
lr = noeud("Logistic Regression", 700, 200, "Regression logistique")
nb = noeud("Naive Bayes", 700, 360, "Naive Bayes")
test = noeud("Test and Score", 950, 200, "Test sur les 25 % restants")
cm = noeud("Confusion Matrix", 1150, 200, "Matrice de confusion")
lignes = noeud("Select Rows", 480, 520, "Medicament personnel")
explique = noeud("Explain Prediction", 950, 520, "Explication (F11)")

lien(fichier, "Data", formule, "Data")
lien(formule, "Data", colonnes, "Data")
lien(colonnes, "Data", echant, "Data")
for l in (rf, lr, nb):
    lien(echant, "Data Sample", l, "Data")
    lien(l, "Learner", test, "Learner")
lien(echant, "Data Sample", test, "Data")
lien(echant, "Remaining Data", test, "Test Data")
lien(test, "Evaluation Results", cm, "Evaluation Results")
lien(colonnes, "Data", lignes, "Data")
lien(rf, "Model", explique, "Model")
lien(echant, "Data Sample", explique, "Background Data")
lien(lignes, "Matching Data", explique, "Data")
attendre(3)

# 1) Fichier : le XLSX brut tel que telecharge (suivi par DVC)
w = widget(fichier)
w.add_path(BRUT)
w.source = w.LOCAL_FILE
w.load_data()
attendre(4)

# 2) Cible : non_rembourse = 1 si TAUX_REMBOURSEMENT vaut 0 %, sinon 0
w = widget(formule)
w.descriptors = [DiscreteDescriptor(name="non_rembourse",
                                    expression="1 if TAUX_REMBOURSEMENT == '0%' else 0",
                                    values=("0", "1"), ordered=False)]
w.currentIndex = 0
w.featuremodel[:] = list(w.descriptors)
w.apply()
attendre(8)
print("fichier ->", None if widget(fichier).data is None else len(widget(fichier).data),
      "| formule recue ->", None if widget(formule).data is None else len(widget(formule).data),
      "| colonnes recues ->", None if widget(colonnes).data is None else [v.name for v in widget(colonnes).data.domain.variables])

# 3) Roles : cible, variables, meta (identifiants et textes), ignorees (fuite de la cible)
w = widget(colonnes)
tout = list(w.used_attrs) + list(w.class_attrs) + list(w.meta_attrs) + list(w.available_attrs)
par_nom = {v.name: v for v in tout}
VARIABLES = ["PPV", "PH", "PRIX_BR", "PRINCEPS_GENERIQUE", "UNITE_DOSAGE1"]
METAS = ["NOM", "DCI1", "DOSAGE1", "FORME", "PRESENTATION"]
IGNOREES = ["CODE", "TAUX_REMBOURSEMENT"]
w.used_attrs[:] = [par_nom[n] for n in VARIABLES]
w.class_attrs[:] = [par_nom["non_rembourse"]]
w.meta_attrs[:] = [par_nom[n] for n in METAS]
w.available_attrs[:] = [par_nom[n] for n in IGNOREES]
valider(w)
attendre(3)

# 4) Echantillon de 75 %, reproductible et stratifie ; le reste (25 %) sert de test
w = widget(echant)
w.sampling_type = w.FixedProportion
w.sampleSizePercentage = 75
w.use_seed = True
w.stratify = True
w.updateindices()          # recalcule l'echantillon avec les nouveaux reglages
valider(w)
attendre(3)

# foret aleatoire : entrainement reproductible (option « Replicable training »)
w = widget(rf)
w.use_random_state = True
w.settings_changed() if hasattr(w, "settings_changed") else None
w.apply() if hasattr(w, "apply") else None
attendre(3)

# 5) Test and Score : apprentissage sur l'echantillon, test sur les donnees restantes, classe cible 1
w = widget(test)
w.resampling = w.TestOnTest
w.class_selection = "1"
if hasattr(w, "_param_changed"):
    w._param_changed()
attendre(20)

# 6) Medicament personnel pour Explain Prediction
w = widget(lignes)
nom = [v for v in w.data.domain.metas if v.name == "NOM"][0]
w.remove_all()
w.add_row(nom, 0, [MEDICAMENT])          # operateur 0 pour une chaine : "est egal a"
w.conditions_changed()
valider(w)
attendre(25)

# --- resultats chiffres (D5, D6) ---
t = widget(test)
from Orange.widgets.evaluate.owtestandscore import results_merge   # noqa: E402
slots = t._successful_slots()
res = results_merge([sl.results.value for sl in slots])
from Orange.widgets.evaluate.owtestandscore import learner_name   # noqa: E402
noms = [learner_name(sl.learner) for sl in slots]
auc = scoring.AUC(res)
f1 = scoring.F1(res, target=1)
print(f"test : {len(res.actual)} lignes")
for k, n in enumerate(noms):
    print(f"  {n:22s} AUC {auc[k]:.4f}  F1 (classe 1) {f1[k]:.4f}")
meilleur = int(auc.argmax())
pred = res.predicted[meilleur]
reel = res.actual
print(f"meilleur apprenant (AUC) : {noms[meilleur]}")
print(f"  matrice : VN {int(((reel == 0) & (pred == 0)).sum())}  FP {int(((reel == 0) & (pred == 1)).sum())}  "
      f"FN {int(((reel == 1) & (pred == 0)).sum())}  VP {int(((reel == 1) & (pred == 1)).sum())}")
c = widget(cm)
c.selected_learner[:] = [meilleur]
if hasattr(c, "_learner_changed"):
    c._learner_changed()
attendre(3)


# --- images des widgets ---
def image(n, nom_fichier, largeur=1000, hauteur=650):
    w = widget(n)
    w.resize(largeur, hauteur)
    w.show()
    attendre(1.5)
    w.grab().save(os.path.join(CAPTURES, nom_fichier))
    print("image", nom_fichier)


image(fichier, "D5_orange_fichier.png", 900, 650)
image(formule, "D5_orange_formule_cible.png", 900, 450)
image(colonnes, "D5_orange_roles_colonnes.png", 900, 650)
image(echant, "D5_orange_echantillon.png", 500, 550)
image(test, "D5_orange_test_and_score.png", 1500, 520)
image(cm, "D6_orange_matrice_confusion.png", 900, 450)
attendre(10)
e = widget(explique)
e.target_index = 1                     # classe expliquee : 1 = non rembourse
e._OWExplainPrediction__target_combo_changed()
attendre(3)
print(f"F11 explication Orange : {e.mo_info} (classe 1)  {e.bv_info}")
r = e._OWExplainPrediction__results
noms_v = [a.name for a in r.transformed_data.domain.attributes]
contrib = sorted(zip(noms_v, r.values[1][0, :]), key=lambda t: -abs(t[1]))
for nv, cv in contrib[:6]:
    print(f"    {nv:28s} {cv:+.4f}")
image(explique, "F11_orange_explain_prediction.png", 1100, 650)

editeur = SchemeEditWidget()
editeur.setRegistry(reg)
editeur.setScheme(scheme)
editeur.resize(1450, 720)
editeur.show()
attendre(2)
editeur.grab().save(os.path.join(CAPTURES, "D5_orange_workflow.png"))
print("image D5_orange_workflow.png")

scheme.save_to(os.path.join(SORTIE, "workflow_remboursement.ows"), pickle_fallback=True)
print("workflow enregistre : orange/workflow_remboursement.ows")
