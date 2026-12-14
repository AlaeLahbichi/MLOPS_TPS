from sklearn.ensemble import GradientBoostingClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

# nom -> (classe, famille, mise à l'échelle nécessaire)
ALGORITHMES = {
    "regression_logistique": (LogisticRegression, "lineaire", True),
    "knn": (KNeighborsClassifier, "plus_proches_voisins", True),
    "arbre_decision": (DecisionTreeClassifier, "arbre_seul", False),
    "gradient_boosting": (GradientBoostingClassifier, "boosting", False),
    "hist_gradient_boosting": (HistGradientBoostingClassifier, "boosting", False),
    "svm": (SVC, "svm", True),
    "bayes_naif": (GaussianNB, "bayesien_naif", False),
    "mlp": (MLPClassifier, "reseau_neurones", True),
}

# Types que skops refuse de charger sans approbation explicite.
TYPES_APPROUVES = [
    "sklearn.tree._tree.Tree",
    "sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor",
]


def construire_modele(nom, hyperparametres=None):
    if nom not in ALGORITHMES:
        raise ValueError(f"Algorithme inconnu : {nom!r}. Choix : {sorted(ALGORITHMES)}")
    classe, _, mise_a_echelle = ALGORITHMES[nom]
    modele = classe(**(hyperparametres or {}))
    # Le scaler est appris dans le Pipeline, donc sur le seul jeu d'entraînement.
    return make_pipeline(StandardScaler(), modele) if mise_a_echelle else modele


def famille(nom):
    return ALGORITHMES[nom][1]
