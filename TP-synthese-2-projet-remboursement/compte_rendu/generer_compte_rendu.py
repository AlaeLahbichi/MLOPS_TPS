"""Genere le compte rendu du TP de synthese 2 (Word puis PDF) a partir du modele du premier compte rendu
(page de garde, styles, pieds de page) et des preuves du projet (sorties de commandes, captures, figures).

Usage : python generer_compte_rendu.py
Les captures Orange sont lues dans ../synthese2-R-2023-000164/reports/captures/orange/ si elles existent
(D5_workflow.png, D5_roles_colonnes.png, D5_test_and_score.png, D6_matrice_confusion.png,
F11_explain_prediction.png) ; sinon un emplacement vide est laisse dans le document."""
import copy
import os
import re
import subprocess

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

ICI = os.path.dirname(os.path.abspath(__file__))
PROJET = os.path.join(ICI, "..", "synthese2-R-2023-000164")
CAP = os.path.join(PROJET, "reports/captures")
ORANGE = os.path.join(CAP, "orange")
FIGS = os.path.join(PROJET, "reports/figures")
MODELE = "/Users/alaethelegend/Desktop/TP/Tp_Synthese_MLOPS/compte_rendu/compterendu_TP_synthese_MLOps_LahbichiAlae.docx"
SORTIE_DOCX = os.path.join(ICI, "compte-rendu_TP_synthese2_LahbichiAlae.docx")
NOM_PDF = "compte-rendu_TP_synthese2_LahbichiAlae.pdf"


def lire(rel, debut=None, fin=None, maxl=118):
    with open(os.path.join(PROJET, rel), encoding="utf-8") as f:
        lignes = f.read().splitlines()
    lignes = lignes[debut:fin]
    return [l if len(l) <= maxl else l[:maxl - 1] + "…" for l in lignes]


# =====================================================================================================
# Construction du document
# =====================================================================================================
class CompteRendu:
    def __init__(self, pages_toc=None):
        self.d = docx.Document(MODELE)
        self.body = self.d.element.body
        self.el = list(self.body.iterchildren())
        self.pages = pages_toc or {}
        self.figures = []          # (numero, legende)
        self.titres = []           # (niveau, texte)
        self.nfig = 0
        self._preparer_modele()

    # ------------------------------------------------------------------ modele
    def _preparer_modele(self):
        el = self.el
        self.p_corps = copy.deepcopy(el[97].find(qn("w:pPr")))
        self.p_puce = copy.deepcopy(el[130].find(qn("w:pPr")))
        self.r_code = copy.deepcopy(el[100].findall(qn("w:r"))[1].find(qn("w:rPr")))
        f = self.r_code.find(qn("w:rFonts"))               # police a chasse fixe disponible partout
        for a in ("w:ascii", "w:hAnsi", "w:cs"):
            f.set(qn(a), "Courier New")
        self.r_code.find(qn("w:sz")).set(qn("w:val"), "21")
        self.p_image = copy.deepcopy(el[121].find(qn("w:pPr")))
        self.legende = copy.deepcopy(el[122])
        self.tableau_modele = copy.deepcopy(el[98])
        self.ancre_lof = el[41]
        self.ancre_toc = el[54]
        self.p_lof = copy.deepcopy(el[42])
        self.p_toc1 = copy.deepcopy(el[57])
        self.p_toc2 = copy.deepcopy(el[58])
        self.concl = [copy.deepcopy(e) for e in el[210:214]]
        # page de garde
        titre = Paragraph(el[6], self.d)
        titre.runs[0].text = "Compte Rendu TP de Synthèse 2 MLOps"
        sous = Paragraph(el[9], self.d)
        sous.runs[0].text = "Projet « Remboursement » : de la donnée versionnée au modèle expliqué"
        nom = Paragraph(el[29], self.d)
        nom.runs[0].text = "Lahbichi Alae"
        annee = Paragraph(el[37], self.d)                  # « Année Universitaire :2026-2027 »
        annee.runs[7].text = "6"
        annee.runs[10].text = "27"
        # suppression de l'ancien contenu (entrees des listes, corps, conclusion) ; on garde la page de garde,
        # les titres « liste des figures », « table des matieres », « introduction » et le sectPr final
        for e in el[42:51] + el[55:88] + el[93:216]:
            self.body.remove(e)

    # ------------------------------------------------------------------ elements de texte
    def _runs(self, p, texte):
        """`code` -> police Consolas bleue ; **gras** -> gras."""
        for morceau in re.split(r"(`[^`]+`|\*\*[^*]+\*\*)", texte):
            if not morceau:
                continue
            if morceau.startswith("`"):
                r = p.add_run(morceau[1:-1])
                r._r.insert(0, copy.deepcopy(self.r_code))
            elif morceau.startswith("**"):
                r = p.add_run(morceau[2:-2])
                r.bold = True
            else:
                p.add_run(morceau)

    def para(self, texte):
        p = self.d.add_paragraph()
        p._p.insert(0, copy.deepcopy(self.p_corps))
        self._runs(p, texte)
        return p

    def puce(self, texte):
        p = self.d.add_paragraph()
        p._p.insert(0, copy.deepcopy(self.p_puce))
        p.add_run("–  ")
        self._runs(p, texte)

    def titre1(self, texte):
        p = self.d.add_paragraph(texte, style="Heading 1")
        p.paragraph_format.page_break_before = True
        self.titres.append((1, texte))

    def titre2(self, texte):
        self.d.add_paragraph(texte, style="Heading 2")
        self.titres.append((2, texte))

    def code(self, lignes):
        if isinstance(lignes, str):
            lignes = lignes.splitlines()
        for k, l in enumerate(lignes):
            p = self.d.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(1.2)
            pf.right_indent = Cm(1.0)
            pf.space_before = Pt(4 if k == 0 else 0)
            pf.space_after = Pt(6 if k == len(lignes) - 1 else 0)
            pf.line_spacing = 1.0
            pf.keep_with_next = k < len(lignes) - 1 and len(lignes) < 25
            ppr = p._p.get_or_add_pPr()
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "F2F4F8")
            ppr.append(shd)
            r = p.add_run(l if l else " ")
            r.font.name = "Courier New"
            r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:hAnsi"), "Courier New")
            r.font.size = Pt(7.5)
            r.font.color.rgb = RGBColor(0x20, 0x20, 0x20)

    def _legende(self, texte):
        self.nfig += 1
        self.figures.append((self.nfig, texte))
        lg = copy.deepcopy(self.legende)
        ts = lg.findall(".//" + qn("w:t"))
        ts[1].text = str(self.nfig)
        ts[2].text = f" . {texte}"
        self.body.insert(self.body.index(self.body[-1]), lg)

    def figure(self, chemin, legende, largeur=16.0):
        p = self.d.add_paragraph()
        p._p.insert(0, copy.deepcopy(self.p_image))
        p.add_run().add_picture(chemin, width=Cm(largeur))
        self._legende(legende)

    def capture(self, nom, legende, largeur=16.0, attendue=None):
        """Capture Orange : inseree si le fichier existe, sinon emplacement vide encadre."""
        chemin = os.path.join(ORANGE, nom)
        if os.path.exists(chemin):
            self.figure(chemin, legende, largeur)
            return
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.space_before = Pt(6); pf.space_after = Pt(4); pf.keep_with_next = True
        pf.left_indent = Cm(1.5); pf.right_indent = Cm(1.5)
        ppr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        for cote in ("top", "left", "bottom", "right"):
            b = OxmlElement(f"w:{cote}")
            b.set(qn("w:val"), "dashed"); b.set(qn("w:sz"), "8"); b.set(qn("w:space"), "12"); b.set(qn("w:color"), "8EAADB")
            bdr.append(b)
        ppr.append(bdr)
        for k, t in enumerate(["", "[ Capture Orange à insérer ]", attendue or "", "", ""]):
            r = p.add_run(t)
            r.italic = True
            r.font.color.rgb = RGBColor(0x8E, 0xAA, 0xDB)
            r.font.size = Pt(10)
            if k < 4:
                r.add_break()
        self._legende(legende)

    def tableau(self, entete, lignes, largeurs=None):
        t = copy.deepcopy(self.tableau_modele)
        rangs = t.findall(qn("w:tr"))
        proto_h, proto_d = rangs[0], rangs[1]
        for r in rangs:
            t.remove(r)
        n = len(entete)
        largeurs = largeurs or [1] * n
        w = [int(9500 * x / sum(largeurs)) for x in largeurs]
        grille = t.find(qn("w:tblGrid"))
        for g in list(grille):
            grille.remove(g)
        for x in w:
            gc = OxmlElement("w:gridCol"); gc.set(qn("w:w"), str(x)); grille.append(gc)

        def rang(proto, valeurs):
            r = copy.deepcopy(proto)
            cellules = r.findall(qn("w:tc"))
            while len(cellules) < n:
                r.append(copy.deepcopy(cellules[-1])); cellules = r.findall(qn("w:tc"))
            for c in cellules[n:]:
                r.remove(c)
            for c, v, x in zip(r.findall(qn("w:tc")), valeurs, w):
                tcw = c.find(qn("w:tcPr")).find(qn("w:tcW"))
                if tcw is not None:
                    tcw.set(qn("w:w"), str(x))
                ps = c.findall(qn("w:p"))
                for p in ps[1:]:
                    c.remove(p)
                p = ps[0]
                runs = p.findall(qn("w:r"))
                rpr = None
                if runs and runs[0].find(qn("w:rPr")) is not None:
                    rpr = copy.deepcopy(runs[0].find(qn("w:rPr")))
                for x_ in runs:
                    p.remove(x_)
                for i, ligne in enumerate(str(v).split("\n")):
                    for j, morceau in enumerate(re.split(r"(\*\*[^*]+\*\*)", ligne)):
                        if not morceau and not (i == 0 and j == 0):
                            continue
                        rr = OxmlElement("w:r")
                        rp = copy.deepcopy(rpr) if rpr is not None else OxmlElement("w:rPr")
                        if morceau.startswith("**"):
                            rp.append(OxmlElement("w:b")); morceau = morceau[2:-2]
                        rr.append(rp)
                        if i and j == 0:
                            rr.append(OxmlElement("w:br"))
                        tt = OxmlElement("w:t"); tt.set(qn("xml:space"), "preserve"); tt.text = morceau
                        rr.append(tt); p.append(rr)
            return r
        t.append(rang(proto_h, entete))
        for l in lignes:
            t.append(rang(proto_d, l))
        self.body.insert(self.body.index(self.body[-1]), t)
        self.d.add_paragraph()

    # ------------------------------------------------------------------ listes et fin
    def listes(self):
        pos = self.ancre_lof
        for n, lg in self.figures:
            e = copy.deepcopy(self.p_lof)
            self._entree(e, f"Figure {n} . {lg}", self.pages.get(("fig", n), ""))
            pos.addnext(e); pos = e
        pos = self.ancre_toc
        entrees = [(1, "LISTE DES FIGURES"), (1, "TABLE DES MATIÈRES"), (1, "INTRODUCTION GENERALE")] + self.titres
        for niv, tx in entrees:
            e = copy.deepcopy(self.p_toc1 if niv == 1 else self.p_toc2)
            self._entree(e, tx, self.pages.get(("titre", tx), ""))
            pos.addnext(e); pos = e

    @staticmethod
    def _entree(e, texte, page):
        """Remplace le contenu (champ compris) d'une entree de liste par 'texte<TAB>page'."""
        ppr = e.find(qn("w:pPr"))
        rpr = None
        for r in e.findall(".//" + qn("w:r")):
            if r.find(qn("w:t")) is not None and r.find(qn("w:rPr")) is not None:
                rpr = copy.deepcopy(r.find(qn("w:rPr")))
                break
        for x in list(e):
            if x is not ppr:
                e.remove(x)
        for morceau, tab in ((texte, False), (str(page), True)):
            r = OxmlElement("w:r")
            if rpr is not None:
                r.append(copy.deepcopy(rpr))
            if tab:
                r.append(OxmlElement("w:tab"))
            t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = morceau
            r.append(t); e.append(r)

    def enregistrer(self, chemin):
        self.listes()
        self.d.save(chemin)


# =====================================================================================================
# Contenu
# =====================================================================================================
def contenu(c):
    # ------------------------------------------------------------------ introduction
    c.para("Ce second TP de synthèse du module « Déploiement d'applications intelligentes » reprend l'ensemble des "
           "notions vues du TP 1 au TP 8 : Git, MLflow, pipeline reproductible, DVC, AutoML, outils low-code, "
           "orchestration et explicabilité. Aucun code n'était fourni : à partir de données réelles du portail "
           "**data.gov.ma** et d'un cahier des charges, il fallait construire seul tout le projet et prouver chaque "
           "réponse.")
    c.para("Les données sont le référentiel des médicaments de la CNOPS (2014). La mission consiste à prédire, à partir "
           "des seules caractéristiques d'une présentation, si elle est **non remboursée** (classe 1, taux de "
           "remboursement de 0 %), pour aider les gestionnaires à repérer les dossiers à examiner en priorité, puis à "
           "livrer ce modèle comme un vrai produit : données versionnées, essais tracés, pipeline reproductible, modèle "
           "servi, réentraînement automatisé et décisions explicables.")
    c.tableau(["Élément", "Valeur"], [
        ["Étudiant", "LAHBICHI Alae — matricule R-2023-000164"],
        ["Graine personnelle G", "164 (4 derniers chiffres du matricule)"],
        ["Dépôt / expérience MLflow", "synthese2-R-2023-000164 / medicaments-R-2023-000164"],
        ["Modèles enregistrés", "remboursement-rf (forêt) et remboursement-automl (FLAML, LightGBM)"],
        ["Flux Prefect / Node-RED", "reentrainement-medicaments / « Alerte remboursement R-2023-000164 »"],
        ["Médicament personnel", "STRATTERA 18 MG — ATOMOXETINE — CODE 6118001071074 (rang 164)"],
        ["Système et versions", "macOS, Python 3.12.11, scikit-learn 1.9.1, pandas 3.0.6, DVC 3.67.1,\n"
                                "MLflow 3.17.1, FLAML 2.7.0, H2O 3.46, Prefect 3.9.2, Orange 3.41, Node-RED 5.0.9"],
    ], [1, 2.4])
    c.para("Chaque réponse porte le numéro de la question et s'appuie sur une preuve : sortie de commande (dossier "
           "`reports/`), extrait de fichier, graphique ou capture d'écran montrant le matricule.")

    # ================================================================== PHASE A
    c.titre1("Partie 1 : Phase A — Projet, Git et données")
    c.para("Le dépôt `synthese2-R-2023-000164` suit l'arborescence imposée : `data/brut/` (XLSX téléchargé, jamais "
           "modifié, suivi par DVC), `data/prepare/` (train et test produits par le pipeline), `src/` (un script par "
           "responsabilité), `flows/`, `nodered/`, `orange/`, `reports/`, `params.yaml`, `dvc.yaml`, `dvc.lock`, "
           "`MLproject`, `requirements.txt` (versions figées) et `MODEL_CARD.md`. Aucune valeur réglable n'est écrite "
           "en dur : tous les scripts lisent `params.yaml` via `src/config.py`.")
    c.titre2("1.1.  A1 — .venv/ et mlruns/ ne seront jamais commités")
    c.para("La commande `git check-ignore -v .venv/ mlruns/` le prouve : pour chaque chemin, Git affiche le fichier, "
           "la ligne et la règle du `.gitignore` qui l'exclut. Un chemin non ignoré n'apparaîtrait pas (code retour 1).")
    c.code(lire("reports/phaseA_gitignore.txt"))
    c.titre2("1.2.  A2 — Fichier téléchargé et fiche du portail")
    c.tableau(["Élément", "Valeur"], [
        ["Taille", "530 243 octets (identique à la taille déclarée par le portail)"],
        ["Empreinte MD5", "68a57c72d5eeb4c5256fba3322393d32"],
        ["Licence", "Open Data Commons Open Database License (ODbL)"],
        ["Mise à jour", "ressource déposée le 18/12/2017 ; fiche modifiée le 13/12/2021"],
    ], [1, 2.4])
    c.code(lire("reports/phaseA_fiche_portail.txt"))
    c.titre2("1.3.  A3 — Volume et cible")
    c.para("Le fichier compte **5 917 lignes** et **12 colonnes** ; **1 977** présentations sont non remboursées, soit "
           "**33,41 %** (sortie de `src/explorer.py`).")
    c.code(lire("reports/phaseA_exploration.txt", 0, 3))
    c.titre2("1.4.  A4 — La colonne DOSAGE1")
    c.para("**181** valeurs sont vides et **946** ne sont pas convertibles en nombre (vides compris), soit 765 valeurs "
           "non vides et non numériques. Trois exemples : `1 / 125`, `500 / 62.5`, `100 / 12.5` (761 cas) sont des "
           "**associations de deux molécules** (dosage de la première / de la seconde, par exemple amoxicilline "
           "500 mg / acide clavulanique 62,5 mg) ; `0,25` et `0,5` (4 cas) sont des décimaux écrits avec une virgule.")
    c.para("En les remplaçant par 0, on perd l'information de dosage et on mélange dans une même valeur « vide », "
           "« association » et « vraiment 0 ». Ce 0 devient un indicateur caché d'association : 56,24 % de non "
           "remboursés quand le dosage vaut 0, contre 29,07 % sinon.")
    c.code(lire("reports/phaseA_exploration.txt", 4, 31))
    c.titre2("1.5.  A5 — DCI la plus fréquente")
    c.para("**AMOXICILLINE, avec 157 présentations.** La variable `nb_meme_dci` mesure la concurrence autour d'une "
           "molécule : plus une DCI a de présentations (génériques nombreux, molécule ancienne et courante), plus elle "
           "est remboursée. Le taux de non-remboursement passe de 70,59 % pour une DCI unique à 11,04 % au-delà de 20 "
           "présentations : c'est donc une variable très informative.")
    c.tableau(["nb_meme_dci", "Taux non remboursé", "Présentations"],
              [["1", "70,59 %", "408"], ["2 à 5", "53,51 %", "1 398"], ["6 à 20", "35,96 %", "1 955"],
               ["plus de 20", "11,04 %", "2 156"]])
    c.titre2("1.6.  A6 — Découpage avec la graine G = 164")
    c.para("**4 437** lignes d'entraînement et **1 480** de test ; taux de classe 1 : global 33,41 %, entraînement "
           "33,40 %, test 33,45 %. Les taux sont presque identiques parce que le découpage est **stratifié** sur la "
           "cible (`stratify=y`) : chaque partie garde la proportion de classe 1. L'égalité ne peut pas être exacte car "
           "1 977 × 0,25 n'est pas un entier.")
    c.code(lire("reports/phaseA_decoupage.txt"))

    # ================================================================== PHASE B
    c.titre1("Partie 2 : Phase B — Versionner les données et le pipeline")
    c.titre2("2.1.  B1 — Le fichier brut sous DVC")
    c.para("Après `dvc add`, Git ne suit plus le XLSX mais le petit fichier "
           "`ref-des-medicaments-cnops-2014.xlsx.dvc` (ainsi que `.dvc/config` et `.dvcignore`) ; le XLSX est ignoré "
           "par Git. L'empreinte inscrite dans le fichier `.dvc` est **identique au MD5 relevé en A2** : DVC identifie "
           "le fichier par son contenu.")
    c.code(lire("reports/B1_dvc_add.txt"))
    c.titre2("2.2.  B2 — Stockage DVC local ../stockage-dvc")
    c.para("`dvc remote add -d stockage ../stockage-dvc` puis `dvc push`. Le dossier contient "
           "`files/md5/68/a57c72d5eeb4c5256fba3322393d32`. Les noms sont illisibles car le stockage est **adressé par "
           "contenu** : chaque fichier est rangé sous son empreinte MD5 (les deux premiers caractères forment le "
           "sous-dossier). Un même contenu n'est stocké qu'une fois et son intégrité est vérifiable.")
    c.code(lire("reports/B2_stockage.txt"))
    c.titre2("2.3.  B3 — Version 2 des données et retour à la version 1")
    c.para("`python src/creer_v2.py` retire les 208 présentations dont le PPV vaut 0 : la v2 compte **5 709 lignes**. "
           "Les étiquettes Git `donnees-v1` et `donnees-v2` marquent les deux versions. Pour ramener exactement la v1 : "
           "`git checkout donnees-v1 -- data/brut/ref-des-medicaments-cnops-2014.xlsx.dvc` puis "
           "`dvc checkout data/brut/ref-des-medicaments-cnops-2014.xlsx.dvc`. La preuve : le MD5 du fichier redevient "
           "`68a57c72…3322393d32` (valeur de A2) et le fichier compte de nouveau 5 917 lignes.")
    c.code(lire("reports/B3_retour_v1.txt"))
    c.titre2("2.4.  B4 — Le graphe dvc dag")
    c.para("Le pipeline enchaîne `valider → preparer → entrainer → evaluer` à partir du fichier brut suivi par DVC.")
    c.code(lire("reports/B4_dvc_dag.txt"))
    c.tableau(["Étape", "Dépendances", "Paramètres", "Sorties"], [
        ["valider (B7)", "XLSX brut, src/valider.py", "validation", "reports/validation.json"],
        ["preparer", "validation.json, XLSX brut, src/decouper.py,\nsrc/preparation.py, src/config.py",
         "etudiant.graine,\ndecoupage.taille_test", "data/prepare/train.csv,\ntest.csv"],
        ["entrainer", "train.csv, src/entrainer.py", "etudiant.graine, modele.\nn_estimators, modele.max_depth",
         "models/model.pkl"],
        ["evaluer", "test.csv, model.pkl, src/evaluer.py", "qualite.seuil_f1", "reports/metrics.json (métrique)"],
    ], [1, 2.2, 1.6, 1.5])
    c.titre2("2.5.  B5 — Deux fois dvc repro, puis changement de profondeur")
    c.para("La seconde exécution répond `Stage '…' didn't change, skipping` puis **Data and pipelines are up to "
           "date.** : DVC compare les empreintes des dépendances, des paramètres et des sorties avec celles de "
           "`dvc.lock` ; rien n'ayant changé, rien n'est relancé. En modifiant seulement `modele.max_depth` (12 → 8), "
           "**`entrainer` et `evaluer` sont relancées** ; `preparer` est sautée car ce paramètre ne fait pas partie de "
           "ses dépendances.")
    c.code(lire("reports/B5_repro2.txt") + [""] + lire("reports/B5_repro_profondeur.txt"))
    c.titre2("2.6.  B6 — Expériences DVC : profondeurs 8, 12 et 16")
    c.para("Les expériences sont lancées avec `dvc exp run -S modele.max_depth=…`, sans modifier `params.yaml` à la "
           "main ; `dvc exp show` les affiche rattachées à leur commit de départ.")
    c.code(lire("reports/dvc_exp_show.txt"))
    c.tableau(["Expérience", "max_depth", "F1", "Précision", "Rappel"], [
        ["profondeur-8", "8", "0,6667", "0,7642", "0,5912"], ["profondeur-12", "12", "0,7445", "0,7854", "0,7077"],
        ["profondeur-16", "16", "**0,7783**", "0,7852", "**0,7714**"]])
    c.para("Je retiens **16** : meilleur F1 (+0,034), gagné entièrement par le rappel (+6 points) à précision égale, "
           "donc plus de médicaments non remboursés repérés sans plus de fausses alertes. Réserve : le choix est fait "
           "sur le jeu de test ; une validation croisée sur l'entraînement serait plus rigoureuse. `params.yaml` reste "
           "à 12, profondeur du modèle de référence imposée par l'énoncé.")
    c.titre2("2.7.  B7 — Étape de validation des données brutes")
    c.para("`src/valider.py`, première étape du pipeline, lit ses règles dans `params.yaml` : (1) les 12 colonnes "
           "attendues sont présentes ; (2) `PPV`, `PH`, `PRIX_BR` sont numériques et jamais négatifs ; (3) "
           "`TAUX_REMBOURSEMENT` ∈ {0 %, 70 %} et `PRINCEPS_GENERIQUE` ∈ {P, G} ; (4) au moins 1 000 lignes et aucun "
           "`CODE` en double. Sur une copie du fichier sans la colonne PPV :")
    c.code(lire("reports/B7_validation_refus.txt"))
    c.titre2("2.8.  B8 — Pipeline complet avec une profondeur de 2")
    c.para("`valider` et `preparer` sont sautées, `entrainer` tourne, puis `evaluer` calcule **F1 = 0,3529** "
           "(précision 0,8293, rappel 0,2242) et s'arrête avec un code d'erreur. Le seuil est lu dans **`params.yaml`, "
           "clé `qualite.seuil_f1`**, par `src/evaluer.py`. L'étape ayant échoué, `dvc.lock` n'enregistre pas "
           "`evaluer` et le pipeline reste « à refaire ».")
    c.code(lire("reports/B8_profondeur2.txt"))

    # ================================================================== PHASE C
    c.titre1("Partie 3 : Phase C — Suivre, enregistrer, promouvoir, servir")
    c.para("Le serveur MLflow est lancé avec une base SQLite sur le port 5000 : `mlflow server --backend-store-uri "
           "sqlite:///mlflow.db --artifacts-destination ./mlartifacts --port 5000`. Toutes les exécutions vont dans "
           "l'expérience `medicaments-R-2023-000164` et portent le tag `matricule = R-2023-000164`. Le script "
           "`src/entrainer_mlflow.py` (point d'entrée du MLproject) entraîne un modèle sur une version des données et "
           "journalise paramètres, métriques et modèle (signature et exemple d'entrée).")
    c.titre2("3.1.  C1 — Quatre exécutions sur les données v2")
    c.tableau(["Exécution", "F1", "Précision", "Rappel"], [
        ["Forêt, profondeur 8", "0,6667", "0,7642", "0,5912"], ["Forêt, profondeur 12", "0,7445", "0,7854", "0,7077"],
        ["Forêt, profondeur 16", "**0,7783**", "0,7852", "0,7714"], ["Régression logistique", "0,4885", "0,6383", "0,3956"]])
    c.para("Les trois forêts retrouvent exactement les valeurs des expériences DVC (B6), ce qui confirme la "
           "reproductibilité (même découpage, même graine). La régression logistique est nettement en dessous.")
    c.code([l for l in lire("reports/C/C1_executions.txt") if not l.startswith(("🏃", "🧪"))])
    c.figure(os.path.join(CAP, "C1_runs_mlflow.png"), "Exécutions de l'expérience medicaments-R-2023-000164 dans MLflow")
    c.titre2("3.2.  C2 — Le réglage qui influence le plus le F1")
    c.para("Dans la vue de comparaison des quatre exécutions, le graphique **Parallel Coordinates Plot** (axes algo, "
           "max_depth, n_estimators, f1) montre que, `n_estimators` restant fixé à 200, c'est **la profondeur "
           "`max_depth`** qui fait varier le F1 entre forêts : les lignes partent de 8, 12 et 16 et arrivent dans le "
           "même ordre sur l'axe f1 (0,667 → 0,745 → 0,778). Le choix de l'algorithme pèse encore plus (régression "
           "logistique à 0,488), mais parmi les réglages d'un même modèle, la profondeur domine.")
    c.figure(os.path.join(CAP, "C2_comparaison_haut.png"), "Vue de comparaison MLflow : coordonnées parallèles")
    c.titre2("3.3.  C3 — Signature du modèle de référence")
    c.para("La signature compte **9 entrées**. `ppv` est de type **double** et `generique` de type **long** (entier) ; "
           "la sortie est un tenseur `int64` (classe prédite). Quand le modèle est servi, la signature sert de "
           "contrat : le serveur vérifie chaque requête (colonnes présentes, types convertibles) et refuse une requête "
           "non conforme avec un message clair (voir C6) au lieu de produire une prédiction fausse en silence ; elle "
           "documente aussi l'interface pour les applications clientes.")
    c.code(lire("reports/C/C3_signature.txt", 2, None))
    c.figure(os.path.join(CAP, "C3_signature_version2.png"), "Schéma (signature) de la version 2 de remboursement-rf", 12.5)
    c.titre2("3.4.  C4 — Deux versions au registre, alias et prédiction du médicament personnel")
    c.para("`remboursement-rf` version 1 est entraînée sur les **données v1** (F1 0,7434) et version 2 sur les "
           "**données v2** (F1 0,7445). `python src/registre.py promouvoir` place **production sur la v2** et "
           "**staging sur la v1**. Chargé par son alias (`models:/remboursement-rf@production`), le modèle donne au "
           "médicament personnel **STRATTERA 18 MG (CODE 6118001071074)** une probabilité de **0,8489** d'être non "
           "remboursé : classe 1, ce qui est correct.")
    c.code(lire("reports/C/C4_registre.txt"))
    c.figure(os.path.join(CAP, "C4_registre_versions.png"), "Registre : production sur la version 2, staging sur la version 1")
    c.titre2("3.5.  C5 — Retour arrière : production désigne la v1")
    c.para("`python src/registre.py retour` déplace l'alias production vers la version 1. **Il n'y a rien à modifier "
           "dans le code de l'application** : elle charge `models:/remboursement-rf@production` et non un numéro de "
           "version. Il faut seulement **redémarrer ou recharger** l'application (ou le service), car l'alias est "
           "résolu au moment du chargement : un processus déjà lancé garde en mémoire le modèle chargé. Après "
           "rechargement, la probabilité du médicament personnel devient 0,6669 (modèle v1).")
    c.code(lire("reports/C/C5_retour_arriere.txt"))
    c.figure(os.path.join(CAP, "C5_retour_arriere_registre.png"), "Registre après le retour arrière : production et staging sur la version 1")
    c.titre2("3.6.  C6 — Service du modèle de production sur le port 8000")
    c.para("`mlflow models serve -m \"models:/remboursement-rf@production\" -p 8000 --env-manager local`. Sur cette "
           "machine, le port 8000 en IPv4 était déjà occupé par deux autres projets en cours d'exécution : le service "
           "écoute donc sur le port 8000 de la boucle locale IPv6 (`[::1]:8000`), sans arrêter ces projets. "
           "Requête valide (médicament personnel) : **code HTTP 200**, réponse `{\"predictions\": [1]}`. Requête sans "
           "`dosage` : **code HTTP 400**, `INVALID_PARAMETER_VALUE` / `SCHEMA_ENFORCEMENT_FAILED` avec le message "
           "**« Model is missing inputs ['dosage'] »** : c'est la signature qui protège le service.")
    c.code(lire("reports/C/C6_requetes.txt", 9, None, 118))
    c.titre2("3.7.  C7 — Le service attend les 9 variables construites")
    c.para("Une application qui ne connaît que les colonnes du référentiel (`PPV`, `DOSAGE1 = \"500 / 62.5\"`, "
           "`PRINCEPS_GENERIQUE = \"P\"`, `FORME`, `DCI1`…) devrait **réécrire la préparation** : risque de divergence "
           "entre entraînement et production (training/serving skew), règles dupliquées, et `nb_meme_dci` impossible "
           "à calculer sans le référentiel complet.")
    c.para("**Solution proposée et testée** (`src/modele_brut.py`) : un modèle MLflow `pyfunc` qui reçoit les colonnes "
           "**brutes** et applique lui-même la fonction `preparer()` (la même qu'à l'entraînement) ; `nb_meme_dci` est "
           "lu dans une **table de comptage par DCI figée à l'entraînement**, enregistrée comme artefact du modèle. "
           "Pour un médicament nouveau, `nb_meme_dci` vaut le nombre de présentations de sa DCI dans le référentiel "
           "connu ; si sa DCI est inconnue, il vaut **1** (lui-même) : le modèle le traite comme une molécule rare. Il "
           "faut donc mettre à jour la table à chaque nouvelle version du référentiel.")
    c.code(lire("reports/C/C7_modele_brut.txt")[-3:])
    c.titre2("3.8.  C8 — Ce qu'apporte mlflow run . avec le fichier MLproject")
    c.para("Le fichier `MLproject` déclare le nom du projet, ses points d'entrée (`main`, `pipeline`) et leurs "
           "paramètres typés avec valeurs par défaut. Par rapport à `python src/entrainer_mlflow.py`, `mlflow run .` "
           "(1) **valide et convertit les paramètres** (profondeur de type float), (2) crée l'exécution et la relie "
           "automatiquement au **commit Git** (`a62d143`), au type de source `PROJECT` et au point d'entrée, (3) peut "
           "recréer l'environnement (ici `--env-manager local`) et (4) peut lancer le même projet depuis une URL Git, "
           "sur une autre machine. L'exécution est donc reproductible et traçable sans connaître le script interne.")
    c.code(lire("../synthese2-R-2023-000164/MLproject"))
    c.figure(os.path.join(CAP, "C8_run_mlproject.png"), "Exécution lancée par mlflow run : source, commit et paramètres")

    # ================================================================== PHASE D
    c.titre1("Partie 4 : Phase D — AutoML et low-code")
    c.para("Même découpage (données v2, 25 % de test stratifié, graine 164) et même métrique (F1 de la classe 1) : "
           "seul l'outil change. Le modèle de référence (forêt, profondeur 12) obtient F1 = 0,7445 sur ce test.")
    c.titre2("4.1.  D1 — FLAML, budget de 60 s")
    c.para("`python src/automl_flaml.py 60` (métrique `f1`, `seed=164`, validation croisée 5 plis). FLAML essaie 11 "
           "configurations et retient **LightGBM (`lgbm`)** : 98 arbres, 507 feuilles, taux d'apprentissage 0,30. "
           "F1 de test **0,8647** (précision 0,8725, rappel 0,8571), soit **+0,12** par rapport à la forêt de "
           "référence (0,7445).")
    c.code(lire("reports/D/D1_D2_flaml.txt", 0, 6))
    c.titre2("4.2.  D2 — FLAML, budget de 120 s")
    c.para("Avec 120 s, FLAML retient **la même configuration LightGBM** et le F1 de test reste **0,8647** : il ne "
           "s'améliore pas. Un budget plus grand permet seulement d'essayer davantage de configurations ; le choix se "
           "fait sur la validation croisée de l'entraînement (0,8313), pas sur le test. Si la meilleure configuration "
           "est trouvée tôt, ou si les essais supplémentaires améliorent la validation sans mieux généraliser "
           "(sur-ajustement à la validation), le score de test ne bouge pas, ou peut même baisser. Ici, la seconde "
           "recherche n'a fait que 10 essais : le temps par essai dépend de la configuration tirée et de la charge de "
           "la machine. Un budget en secondes rend d'ailleurs la recherche moins reproductible qu'un nombre d'essais fixé.")
    c.code(lire("reports/D/D1_D2_flaml.txt", 6, None))
    c.titre2("4.3.  D3 — H2O AutoML, 10 modèles, réseaux de neurones exclus")
    c.para("`H2OAutoML(max_models=10, seed=164, exclude_algos=[\"DeepLearning\"], project_name=\"remboursement-"
           "R-2023-000164\")`. Le classement contient 12 lignes (10 modèles et 2 ensembles empilés). Le modèle en tête "
           "est **StackedEnsemble_AllModels** ; la métrique de classement est l'**AUC** en validation croisée 5 plis "
           "(**0,9354**). Sur notre jeu de test, son F1 vaut **0,8157** au seuil choisi par H2O (maximisation du F1) et "
           "0,8162 au seuil 0,5. XGBoost n'est pas disponible dans H2O sur macOS ARM et a été sauté. Deux lancements "
           "ont donné exactement le même classement : la graine rend H2O reproductible.")
    h2o = [l for l in lire("reports/D/D3_h2o.txt", maxl=110)
           if re.match(r"^\s*(\d+ |model_id)", l) or l.startswith(("modele en tete", "test,"))]
    c.code([re.sub(r"\s+(logloss|\d\.\d+)\s+(aucpr|\d\.\d+)\s+.*$", "", l) for l in h2o])
    c.figure(os.path.join(CAP, "D3_h2o_flow_leaderboard.png"),
             "Classement H2O AutoML dans H2O Flow (projet remboursement-R-2023-000164, graine 164)")
    c.titre2("4.4.  D4 — remboursement-automl servi sur le port 8100 et latence")
    c.para("Le meilleur modèle AutoML est celui de FLAML (F1 0,8647 contre 0,8157 pour H2O). Il est enregistré sous "
           "**`remboursement-automl`** avec l'alias **production** (`src/enregistrer_automl.py`), puis servi sur le "
           "port 8100. Sur ce Mac, le serveur `uvicorn` chargeait trois copies de la bibliothèque OpenMP "
           "(scikit-learn, torch et LightGBM) et s'arrêtait (SIGSEGV) dès que LightGBM calculait. Les 98 arbres ont donc "
           "été exportés en JSON (`booster.dump_model()`) et sont parcourus en Python pur (`src/lgbm_pur_python.py`) : "
           "le contrôle sur les 1 428 lignes de test donne **100 % de prédictions identiques** (écart maximal des "
           "probabilités 5,6 × 10⁻¹⁶). Les deux versions qui plantaient ont été retirées du registre.")
    c.tableau(["Service (50 requêtes)", "Port", "Latence médiane", "Min / max"], [
        ["remboursement-rf (forêt, 200 arbres)", "8000", "15,58 ms", "12,99 / 16,84 ms"],
        ["remboursement-automl (LightGBM, 98 arbres)", "8100", "**1,85 ms**", "1,63 / 2,82 ms"]], [2.4, 0.7, 1.2, 1.4])
    c.para("Le modèle AutoML est **8 fois plus rapide** : il a deux fois moins d'arbres et, surtout, la forêt "
           "scikit-learn configurée avec `n_jobs=-1` démarre un groupe de fils de calcul à chaque requête, ce qui "
           "coûte plus cher que la prédiction d'une seule ligne.")
    c.code(lire("reports/D/D4_enregistrement.txt")[:3] + lire("reports/D/D4_enregistrement.txt")[-1:] + [""]
           + lire("reports/D/D4_latence.txt", -3, None))
    c.figure(os.path.join(CAP, "D4_registre_automl.png"), "Registre remboursement-automl : version de production")
    c.titre2("4.5.  D5 — Orange directement sur le fichier XLSX brut")
    c.para("Le workflow `orange/workflow_remboursement.ows` part du **fichier brut** (widget File). La cible est "
           "construite avec le widget **Formula** : `non_rembourse = 1 if TAUX_REMBOURSEMENT == \"0%\" else 0` "
           "(variable catégorielle 0/1). Rôles des colonnes (widget Select Columns) :")
    c.puce("**Variables** : `PPV`, `PH`, `PRIX_BR`, `PRINCEPS_GENERIQUE`, `UNITE_DOSAGE1` ;")
    c.puce("**Méta** (gardées pour lire les résultats, sans servir à apprendre) : `NOM`, `DCI1`, `DOSAGE1`, `FORME`, "
           "`PRESENTATION`. Orange les lit comme du texte libre (`DOSAGE1` mélange nombres et associations « a / b », "
           "`FORME` et `DCI1` ont des centaines de valeurs) ; les utiliser demanderait un traitement de texte ;")
    c.puce("**Ignorées** : `CODE` (identifiant sans signification, qui ne doit pas être appris) et "
           "`TAUX_REMBOURSEMENT`, car la cible est calculée à partir de lui : le garder serait une **fuite** "
           "(précision artificielle de 100 %).")
    c.para("Le widget **Data Sampler** tire un échantillon de **75 %**, *reproductible* et *stratifié* ; les 25 % "
           "restants (1 427 lignes) servent de test dans **Test and Score** (option « Test on test data », classe "
           "cible 1). La forêt aléatoire est réglée en entraînement reproductible.")
    c.tableau(["Apprenant", "AUC", "F1 (classe 1)"], [
        ["Forêt aléatoire", "**0,888**", "**0,730**"], ["Régression logistique", "0,804", "0,574"],
        ["Naive Bayes", "0,728", "0,511"]])
    c.para("La forêt aléatoire est la meilleure sur les deux métriques. Son F1 reste inférieur à celui du code (0,7445) "
           "car Orange n'a ici ni `nb_meme_dci` ni `dosage`, les deux variables les plus utiles (voir F1).")
    c.capture("D5_workflow.png", "Workflow Orange (fichier brut, Formula, Select Columns, Data Sampler, apprenants, Test and Score)",
              attendue="vue d'ensemble du workflow dans le canevas Orange")
    c.titre2("4.6.  D6 — Matrice de confusion du meilleur apprenant")
    c.para("Dans la matrice de confusion de la forêt aléatoire (1 427 présentations de test), **142 présentations non "
           "remboursées ont été manquées** (réel 1, prédit 0) ; 313 sont bien repérées, 882 remboursées sont bien "
           "classées et 90 sont de fausses alertes.")
    c.tableau(["Réel \\ Prédit", "0 (remboursé)", "1 (non remboursé)", "Total"], [
        ["0 (remboursé)", "882", "90", "972"], ["1 (non remboursé)", "**142 (manquées)**", "313", "455"],
        ["Total", "1 024", "403", "1 427"]])
    c.capture("D6_matrice_confusion.png", "Matrice de confusion d'Orange (forêt aléatoire)",
              attendue="widget Confusion Matrix, apprenant Forêt aléatoire")
    c.para("À titre de comparaison, la régression logistique manque **233** présentations non remboursées (222 "
           "repérées, 96 fausses alertes) et Naive Bayes **254** (201 repérées, 131 fausses alertes) : la forêt "
           "est aussi l'apprenant qui en manque le moins.")
    c.capture("D6_matrice_regression_logistique.png", "Matrice de confusion d'Orange (régression logistique)", 12.0)
    c.capture("D6_matrice_naive_bayes.png", "Matrice de confusion d'Orange (Naive Bayes)", 12.0)
    c.titre2("4.7.  D7 — Code, AutoML ou low-code ?")
    c.tableau(["Critère", "Code (forêt)", "AutoML (FLAML / H2O)", "Low-code (Orange)"], [
        ["Performance (F1 test)", "0,7445", "0,8647 / 0,8157", "0,730 (variables brutes)"],
        ["Reproductibilité", "totale : Git + DVC +\nparams.yaml + graine", "graine, mais budget en\nsecondes dépendant de la\nmachine (FLAML)", "fichier .ows et options\nreproductibles, chemins\nlocaux, clics manuels"],
        ["Traçabilité", "MLflow + commit Git +\nversion des données", "bonne si lancé par script\njournalisé dans MLflow", "faible : pas de registre\nni d'historique des essais"],
    ], [1.2, 1.3, 1.5, 1.5])
    c.para("**Je mettrais en production le modèle FLAML (LightGBM), mais livré par le code** : c'est le meilleur F1 "
           "(+0,12) et la latence la plus faible (1,85 ms). Pour lever la faiblesse de reproductibilité de l'AutoML, la "
           "configuration trouvée est figée dans le code et réentraînée de façon déterministe dans le pipeline (DVC, "
           "MLflow, règles de qualité et d'explicabilité). Orange reste excellent pour explorer et expliquer, mais pas "
           "pour un produit tracé.")

    # ================================================================== PHASE E
    c.titre1("Partie 5 : Phase E — Automatiser le réentraînement")
    c.para("Le flux Prefect **`reentrainement-medicaments`** (`flows/reentrainement.py`) enchaîne les tâches "
           "`lire_donnees` (2 réessais) → `preparer` (la fonction imposée) → `entrainer` → `evaluer` → "
           "`controler_qualite` (F1 ≥ 0,65 lu dans `params.yaml`) → `controler_explicabilite` (ajoutée en F13) → "
           "`enregistrer` (registre MLflow, alias **staging**). Le serveur Prefect tourne sur le port 4200 et chaque "
           "exécution porte le matricule dans son nom.")
    c.titre2("5.1.  E1 — Graphe du flux, exécution normale et profondeur 2")
    c.para("**Exécution normale** : toutes les tâches se terminent ; état final du flux **Completed** ; F1 0,7445 "
           "et nouvelle version de `remboursement-rf` avec l'alias staging.")
    c.figure(os.path.join(CAP, "E1_prefect_graphe_normal.png"), "Graphe du flux Prefect, exécution normale (Completed)")
    c.para("**Profondeur 2** (`python flows/reentrainement.py --profondeur 2`) : la tâche qui échoue est "
           "**`controler_qualite`**, avec le message **ValueError: F1 0.3529 < seuil 0.65 (params.yaml, "
           "qualite.seuil_f1) : modele refuse** ; `enregistrer` n'est jamais exécutée et l'état final du flux est "
           "**Failed**.")
    c.code([l[:118] for l in lire("reports/E/E1_profondeur2.txt", maxl=400)
            if ("controler" in l and "Finished" in l) or ("Flow run" in l and "Finished" in l)])
    c.figure(os.path.join(CAP, "E1_prefect_profondeur2.png"), "Exécution avec une profondeur de 2 : controler_qualite en échec, flux Failed")
    c.titre2("5.2.  E2 — Planification le 1er de chaque mois à 3 h 15")
    c.para("Le déploiement `mensuel-R-2023-000164` est créé avec `reentrainement.serve(...)` et l'expression cron "
           "**`15 3 1 * *`** (minute 15, heure 3, jour 1, tous les mois, tous les jours de la semaine), fuseau "
           "Africa/Casablanca. L'interface affiche « At 03:15 AM on day 1 of the month » et la **prochaine exécution "
           "le 01/12/2026 à 03:15**.")
    c.code(lire("reports/E/E2_planification.txt"))
    c.figure(os.path.join(CAP, "E2_prefect_deploiement.png"), "Déploiement planifié et prochaine exécution dans Prefect")
    c.titre2("5.3.  E3 — Réessais de la lecture des données")
    c.para("Avec le fichier de données renommé temporairement, la tâche `lire_donnees` échoue avec "
           "`FileNotFoundError` et Prefect fait **3 tentatives** : la première puis **2 réessais** espacés de 2 s "
           "(« Retry 1/2 », « Retry 2/2 », puis « Retries are exhausted »). L'état final de la tâche et du flux est "
           "**Failed**. Le fichier a ensuite été remis en place (MD5 de la v2 vérifié).")
    c.code([l[:118] for l in lire("reports/E/E3_reessais.txt", maxl=400)
            if "lire_donnees" in l and ("Retry" in l or "Retries" in l) or ("Flow run" in l and "Finished" in l)])
    c.figure(os.path.join(CAP, "E3_prefect_reessais.png"), "Journal Prefect : deux réessais puis échec définitif")
    c.titre2("5.4.  E4 — Flux Node-RED d'alerte")
    c.para("Le flux « Alerte remboursement R-2023-000164 » (exporté dans `nodered/flux_alerte_remboursement.json`) "
           "enchaîne les nœuds suivants, dans cet ordre :")
    c.puce("**inject** « Toutes les minutes » (répétition toutes les 60 s, premier envoi au démarrage) ;")
    c.puce("**function** « Requête STRATTERA 18 MG » : construit le corps `dataframe_split` avec les 9 variables du "
           "médicament personnel et l'en-tête JSON ;")
    c.puce("**http request** « POST :8000/invocations » : appelle le service de production, réponse analysée en objet ;")
    c.puce("**switch** « prediction = 1 ? » : laisse passer le message seulement si `payload.predictions[0] == 1` ;")
    c.puce("**function** « Message d'alerte » : rédige l'alerte et met le nœud en statut rouge ;")
    c.puce("**debug** « ALERTE » (barre latérale et console), plus un **debug** « Réponse du service » branché "
           "après la requête HTTP.")
    c.figure(os.path.join(CAP, "E4_nodered_flux.png"), "Flux Node-RED : appel du service toutes les minutes et alerte (prédiction 1)")

    # ================================================================== PHASE F
    c.titre1("Partie 6 : Phase F — Expliquer et auditer le modèle")
    c.para("Sauf mention contraire, les analyses portent sur le **modèle de référence entraîné sur les données v1** "
           "(forêt, 200 arbres, profondeur 12, graine 164 ; F1 de test 0,7434) et sur le médicament personnel. Elles "
           "sont produites par `src/expliquer.py` (sorties dans `reports/F/`, figures dans `reports/figures/`).")
    c.titre2("6.1.  F1 — Importance par permutation et importance MDI")
    c.tableau(["Rang", "Permutation (test, F1, 10 répétitions)", "MDI (forêt)"], [
        ["1", "nb_meme_dci  0,2256 (± 0,020)", "nb_meme_dci  0,2712"], ["2", "dosage  0,1430 (± 0,016)", "dosage  0,1531"],
        ["3", "generique  0,0591 (± 0,004)", "ppv  0,1452"]], [0.5, 2, 1.5])
    c.para("Les deux méthodes s'accordent sur `nb_meme_dci` et `dosage`, mais pas sur la suite. La **MDI** est "
           "calculée sur l'entraînement, à partir des coupures des arbres : elle favorise les variables continues aux "
           "nombreuses valeurs (`ppv`, `ph`, `prix_br` offrent beaucoup de seuils possibles) et partage l'importance "
           "entre variables corrélées. La **permutation** mesure la perte de F1 sur le test quand une variable est "
           "mélangée : les prix étant très corrélés entre eux, mélanger l'un est compensé par les autres "
           "(`prix_br` : 0,015 en permutation contre 0,117 en MDI), tandis que `generique`, binaire et peu utilisée "
           "dans les coupures, a un vrai effet sur le test.")
    c.code(lire("reports/F/F1_importances.txt", 2, 13))
    c.figure(os.path.join(FIGS, "F1_importances.png"), "Importance par permutation (test) et importance MDI")
    c.titre2("6.2.  F2 — Courbes PDP et ICE de nb_meme_dci et de ppv")
    c.para("**nb_meme_dci** : effet fortement **décroissant puis plat** ; la probabilité moyenne d'être non remboursé "
           "passe de 0,55 pour une DCI unique à 0,23 vers 21 présentations, puis se stabilise vers 0,12 à 0,15 "
           "au-delà de 50. **ppv** : légère baisse de 0,49 (prix nul) à environ 0,31 vers 150 DH, puis **plateau** "
           "jusqu'aux prix les plus élevés.")
    c.para("Les courbes ICE **ne sont pas parallèles** : elles partent de niveaux très différents et, une fois "
           "centrées, certaines chutent de 0,8 quand `nb_meme_dci` augmente alors que d'autres restent presque plates. "
           "L'effet d'une variable dépend donc des autres (**interactions**) : la courbe PDP n'est qu'une moyenne qui "
           "masque cette hétérogénéité.")
    c.code(lire("reports/F/F2_pdp.txt"))
    c.figure(os.path.join(FIGS, "F2_pdp_ice.png"), "PDP (rouge) et ICE (bleu) de nb_meme_dci et de ppv")
    c.figure(os.path.join(FIGS, "F2_ice_centrees.png"), "Courbes ICE centrées : hétérogénéité des effets")
    c.titre2("6.3.  F3 — Le médicament personnel")
    c.tableau(["Élément", "Valeur"], [
        ["Nom / DCI / CODE", "STRATTERA 18 MG / ATOMOXETINE / 6118001071074"],
        ["Rang", "164 = G mod 1977, parmi les 1 977 non remboursées (ordre du fichier v1)"],
        ["Présentation", "1 boîte de 28 gélules ; princeps ; taux réel 0 %"],
        ["9 variables", "ppv 1066,3 ; ph 705,4 ; prix_br 1066,3 ; ecart_br 0 ; dosage 18 ;\n"
                        "generique 0 ; nb_meme_dci 10 ; injectable 0 ; comprime 0"],
        ["Probabilité prédite", "**0,6669** → classe 1 : **correctement classé** (seuil 0,5) ; il fait partie du test"],
    ], [1, 3])
    c.titre2("6.4.  F4 — Explication SHAP du médicament personnel")
    c.para("Valeur de base (probabilité moyenne sur l'entraînement) : **0,3346**. Les trois contributions les plus "
           "fortes poussent toutes vers la classe 1 : **`nb_meme_dci` = 10 : +0,142**, **`generique` = 0 (princeps) : "
           "+0,095**, **`ph` = 705,4 : +0,050**. Vérification de l'additivité : 0,3346 + 0,3323 (somme des 9 "
           "contributions) = **0,6669** = probabilité prédite par la forêt.")
    c.code(lire("reports/F/F4_shap.txt"))
    c.figure(os.path.join(FIGS, "F4_shap_waterfall.png"), "Explication SHAP (waterfall) de STRATTERA 18 MG", 13)
    c.titre2("6.5.  F5 — Explication pour le gestionnaire")
    c.para("« Le modèle estime à 67 % le risque que STRATTERA 18 MG ne soit pas remboursé, contre 33 % pour un "
           "médicament moyen. Ce risque élevé vient surtout de ce qu'il s'agit d'un médicament de marque (princeps) "
           "dont la molécule a peu de concurrents sur le marché (10 présentations) et dont le prix hospitalier est "
           "élevé ; il mérite donc d'être examiné en priorité. »")
    c.titre2("6.6.  F6 — Contrefactuels")
    c.para("En inversant seulement le statut (princeps → générique), la probabilité tombe de 0,6669 à **0,1393** : le "
           "modèle changerait d'avis. Ce contrefactuel **n'est pas réaliste** : STRATTERA est la spécialité de "
           "référence de la molécule, un même produit existant ne devient pas générique ; un générique serait un autre "
           "produit, avec un autre nom, un autre prix et un autre laboratoire.")
    c.para("**Second contrefactuel, plausible** : l'arrivée de génériques de l'atomoxétine. Si la molécule passait de "
           "10 à 20 présentations, la probabilité tomberait à **0,3306** (classe 0). Une baisse de prix de moitié "
           "(négociation tarifaire) donnerait 0,4763, mais l'effet du prix n'est pas monotone (0,6540 pour une baisse "
           "de 60 %) : ce levier est moins fiable.")
    c.code(lire("reports/F/F6_contrefactuels.txt", 0, 2) + lire("reports/F/F6_contrefactuels.txt", -8, None))
    c.titre2("6.7.  F7 — LIME avec cinq graines")
    c.para("Avec les graines 164, 1, 2, 3 et 4, **les 9 contributions gardent leur signe** et leur valeur varie peu "
           "(par exemple `ecart_br ≤ 0` : de +0,345 à +0,347). LIME est donc stable ici, mais il **ne concorde pas avec "
           "SHAP** : il place en tête la règle `ecart_br ≤ 0` (+0,347), alors que SHAP la classe quatrième, et il donne "
           "à `generique ≤ 0` un poids légèrement négatif (−0,02) quand SHAP lui donne +0,095. LIME ajuste un modèle "
           "linéaire local sur des intervalles discrétisés et des voisins tirés au hasard ; SHAP (TreeExplainer) est "
           "exact pour les arbres et additif.")
    c.para("**Pour l'explication finale, je retiens SHAP**, en ne mettant en avant que les éléments sur lesquels les "
           "deux méthodes s'accordent en signe : un prix de remboursement égal au prix public (pas d'écart), un nombre "
           "modéré de présentations de la molécule et un prix élevé.")
    c.code(lire("reports/F/F7_lime.txt", 0, 11))
    c.titre2("6.8.  F8 — Équité entre princeps et génériques (Fairlearn)")
    c.tableau(["Modèle", "Groupe", "Taux de prédiction 1", "Fausses alertes", "Taux réel de 1"], [
        ["Avec generique\n(F1 0,7434)", "génériques", "15,8 %", "3,0 %", "24,6 %"], ["", "princeps", "44,5 %", "19,0 %", "41,8 %"],
        ["", "**écart**", "**28,6 points**", "**16,1 points**", ""],
        ["Sans generique\n(F1 0,7144)", "génériques", "16,0 %", "3,5 %", "24,6 %"], ["", "princeps", "37,2 %", "13,6 %", "41,8 %"],
        ["", "**écart**", "**21,3 points**", "**10,1 points**", ""]], [1.3, 1, 1.2, 1.1, 1])
    c.para("Réentraîné sans `generique`, le modèle réduit l'écart (de 28,6 à 21,3 points pour le taux de prédiction 1, "
           "de 16,1 à 10,1 points pour les fausses alertes) mais **l'écart ne disparaît pas**, pour deux raisons : "
           "les princeps sont réellement plus souvent non remboursés (41,8 % contre 24,6 %), et d'autres variables "
           "(prix élevés, `nb_meme_dci`) **portent la même information** que le statut. Le F1 baisse de 0,7434 à "
           "0,7144. Les acteurs pénalisés sont les **laboratoires de princeps et leurs patients** : un médicament "
           "remboursable signalé à tort (fausses alertes à 19 % contre 3 %) subit un examen supplémentaire et des délais.")
    c.titre2("6.9.  F9 — PRIX_BR : une fuite de données ?")
    c.para("`PRIX_BR` (base de remboursement) est fixé **pendant la procédure de remboursement** : pour un médicament "
           "nouveau, au moment où l'on veut la prédiction, il n'est pas encore connu. L'utiliser revient à se servir "
           "d'une information produite par la décision elle-même : c'est une **fuite de données** (fuite temporelle). "
           "Dans 88,4 % des présentations, `PRIX_BR` = `PPV` (taux de non-remboursement 34,8 %, contre 22,9 % sinon).")
    c.para("Sans `prix_br` ni `ecart_br`, le F1 passe de 0,7434 à **0,7339** (−0,0095). La perte est faible : je "
           "retirerais ces deux variables du modèle de production pour obtenir un modèle honnête, utilisable avant la "
           "décision, au prix d'un point de F1.")
    c.code(lire("reports/F/F9_prix_br.txt"))
    c.titre2("6.10.  F10 — Modèles lisibles")
    c.para("La **régression logistique** sur variables standardisées obtient F1 = **0,5032**, contre 0,7434 pour la "
           "forêt. Le coefficient de `generique` vaut **−0,2005** (rapport de cotes **0,818** pour un écart-type de "
           "plus) : être générique diminue un peu la cote d'être non remboursé, mais l'effet linéaire est faible. "
           "**L'arbre de profondeur 2** obtient F1 = **0,6163** avec une règle simple : si `nb_meme_dci` ≤ 12,5 et "
           "`ecart_br` ≤ 0,3, prédire « non remboursé » (1 123 cas sur 2 093) ; sinon « remboursé ».")
    c.para("L'écart de F1 montre que la relation **n'est pas linéaire** : l'effet de `nb_meme_dci` est un seuil suivi "
           "d'un plateau, les prix sont très asymétriques, et les variables interagissent (F2). Deux coupures captent "
           "l'essentiel des seuils (0,62), mais seule la forêt capte les interactions (0,74).")
    c.code(lire("reports/F/F10_modeles_lisibles.txt", 0, 12) + [""] + lire("reports/F/F10_modeles_lisibles.txt", -12, None))
    c.titre2("6.11.  F11 — Explication dans Orange (add-on Explain)")
    c.para("Le widget **Explain Prediction** reçoit la forêt d'Orange, l'échantillon d'apprentissage comme données de "
           "fond, et STRATTERA 18 MG sélectionné avec Select Rows (classe expliquée : 1). Orange prédit lui aussi la "
           "classe 1, pour une valeur de base de 0,35, mais ses deux premières causes sont **`PRIX_BR` = 1066,3 "
           "(+0,35)** et **`PH` = 705,4 (+0,23)**. Ce ne sont **pas** celles de SHAP en Python (`nb_meme_dci` et "
           "`generique`). `PPV` = 1066,3 tire la probabilité vers le bas (−0,08) et le statut de princeps "
           "(`PRINCEPS_GENERIQUE`) n'ajoute que +0,07 et +0,07.")
    c.para("Deux raisons à cet écart : (1) **les variables ne sont pas les mêmes** : le modèle Orange est appris sur "
           "les colonnes brutes, sans `nb_meme_dci`, `dosage` ni `ecart_br` (impossibles à construire sans code), "
           "donc l'information passe par les prix ; (2) **le modèle et la méthode diffèrent** : forêt d'Orange (10 "
           "arbres par défaut, sans limite de profondeur, échantillon de 75 %) et approximation de SHAP par "
           "échantillonnage sur des données de fond, au lieu de TreeExplainer, exact pour les arbres.")
    c.capture("F11_explain_prediction.png", "Orange, Explain Prediction : explication de STRATTERA 18 MG (classe 1)",
              attendue="widget Explain Prediction, classe cible 1")
    c.titre2("6.12.  F12 — Graphiques et fiche du modèle dans l'exécution de production")
    c.para("`python src/journaliser_explications.py` ajoute à l'exécution du modèle de production "
           "(`remboursement-rf@production` = version 1, exécution `reference-registre-v1`) les 4 graphiques "
           "d'explication, les sorties de la phase F et **`MODEL_CARD.md`** (usage prévu, données, modèle, "
           "performances, explications, limites, suivi).")
    c.para("La rubrique la plus difficile à remplir est **« Limites et risques »** : aucune métrique ne la donne "
           "directement. Il faut croiser l'audit d'équité (F8), la fuite possible de `PRIX_BR` (F9), le cas des "
           "médicaments nouveaux (C7) et l'âge des données (2014), puis dire **qui** est pénalisé et dans quelles "
           "conditions le modèle ne doit pas être utilisé : cela demande un jugement, pas seulement un calcul.")
    c.figure(os.path.join(CAP, "F12_mlflow_graphiques.png"), "Artefacts de l'exécution de production : graphiques d'explication et MODEL_CARD.md")
    c.figure(os.path.join(CAP, "F12_mlflow_model_card.png"), "Fiche MODEL_CARD.md affichée dans MLflow")
    c.titre2("6.13.  F13 — Contrôle d'explicabilité dans le flux Prefect")
    c.para("La tâche **`controler_explicabilite`** calcule l'importance par permutation sur le test (F1, 5 "
           "répétitions, graine 164) et **refuse le modèle si une seule variable porte plus de 50 % de l'importance "
           "totale** (seuil `explication.part_max_importance` dans `params.yaml`) : c'est le signe d'une fuite de la "
           "cible ou d'un raccourci qu'aucun gestionnaire ne pourrait justifier.")
    c.para("Démonstration (`--fuite-decision-cnops`) : la colonne `decision_cnops` copie la cible avec 3 % de valeurs "
           "inversées (179 sur 5 709). Le modèle obtient **F1 = 0,9548** (il passerait la règle de qualité), mais "
           "`decision_cnops` porte **92,8 %** de l'importance : **modèle refusé**, flux Failed. Sur les données "
           "normales, la variable dominante est `nb_meme_dci` avec 35,0 % : le modèle est accepté et enregistré "
           "(staging).")
    lignes13 = lire("reports/F/F13_refus_explicabilite.txt", maxl=1000)
    garde = [l for l in lignes13 if ("WARNING" in l and "decision_cnops" in l) or ("evaluer" in l and "F1 " in l)
             or "parts d'importance" in l or ("ERROR" in l and "controler_explicabilite" in l and "failed with" in l)]
    out = []
    for l in garde:
        l = re.sub(r"^\d\d:\d\d:\d\d\.\d+ \| ", "", l)
        while len(l) > 112:
            out.append(l[:112]); l = "    " + l[112:]
        out.append(l)
    c.code(out)
    c.figure(os.path.join(CAP, "F13_prefect_refus_explicabilite.png"), "Flux refusé par le contrôle d'explicabilité (decision_cnops)")


def conclusion(c):
    for e in c.concl:                       # titre « CONCLUSION GENERALE » et son filet, repris du modele
        c.body.insert(c.body.index(c.body[-1]), e)
    c.titres.append((1, "CONCLUSION GENERALE"))
    for t in (
        "Ce second TP de synthèse a permis de parcourir seul la chaîne complète d'un produit d'apprentissage "
        "automatique, à partir de données publiques réelles : données versionnées avec DVC et retour exact à une "
        "version, pipeline reproductible avec étape de validation et règle de qualité, suivi des essais et registre "
        "MLflow avec alias et retour arrière, modèles servis en HTTP, comparaison du code, de l'AutoML et du low-code, "
        "réentraînement orchestré par Prefect et surveillance par Node-RED.",
        "La phase d'explicabilité a été la plus instructive : un modèle à F1 0,74 peut cacher une fuite (PRIX_BR), un "
        "biais entre princeps et génériques que le retrait d'une variable ne supprime pas, et des explications qui "
        "divergent selon la méthode. Le contrôle d'explicabilité ajouté au flux montre qu'un excellent F1 (0,95) ne "
        "suffit pas : un modèle doit aussi être justifiable avant d'être enregistré.",
    ):
        c.para(t)


# =====================================================================================================
def construire(pages=None):
    cr = CompteRendu(pages)
    contenu(cr)
    conclusion(cr)
    cr.enregistrer(SORTIE_DOCX)
    return cr


def pdf():
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", ICI, SORTIE_DOCX],
                   check=True, capture_output=True)
    os.replace(os.path.join(ICI, os.path.basename(SORTIE_DOCX).replace(".docx", ".pdf")), os.path.join(ICI, NOM_PDF))
    return os.path.join(ICI, NOM_PDF)


def numeros_de_page(chemin_pdf, cr):
    """Lit le PDF : numero affiche en pied de page de chaque page, puis page de chaque titre et figure."""
    info = subprocess.run(["pdfinfo", chemin_pdf], capture_output=True, text=True).stdout
    n = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    textes, numeros = [], []
    for i in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", chemin_pdf, "-"],
                           capture_output=True, text=True).stdout
        textes.append(t)
        lignes = [l.strip() for l in t.splitlines() if l.strip()]
        numeros.append(lignes[-1].split()[-1] if lignes else "")
    debut = next(i for i, x in enumerate(numeros) if x == "1")      # premiere page du corps (introduction)
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    pages = {}
    for niv, tx in cr.titres + [(1, "INTRODUCTION GENERALE")]:
        cle = norm(tx)[:40]
        for i in range(debut, n):
            if cle in norm(textes[i]):
                pages[("titre", tx)] = numeros[i]
                break
    for num, lg in cr.figures:
        for i in range(debut, n):
            if re.search(rf"Figure {num} \.", textes[i]):
                pages[("fig", num)] = numeros[i]
                break
    for tx in ("LISTE DES FIGURES", "TABLE DES MATIÈRES"):
        for i in range(n):
            if tx in textes[i]:
                pages[("titre", tx)] = numeros[i]
                break
    return pages


if __name__ == "__main__":
    cr = construire()
    p = pdf()
    pages = numeros_de_page(p, cr)
    cr = construire(pages)
    p = pdf()
    pages2 = numeros_de_page(p, cr)
    if pages2 != pages:                       # troisieme passe si la table a deplace des pages
        cr = construire(pages2)
        p = pdf()
    info = subprocess.run(["pdfinfo", p], capture_output=True, text=True).stdout
    print("DOCX :", SORTIE_DOCX)
    print("PDF  :", p, "-", re.search(r"Pages:\s+(\d+)", info).group(1), "pages,", len(cr.figures), "figures")
