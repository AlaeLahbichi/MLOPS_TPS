# Travaux pratiques MLOps

Ce dépôt rassemble les TPs et projets MLOps. Chaque dossier de TP possède son propre README avec les prérequis, les variables à configurer et les commandes de lancement. Commencer par le README du projet concerné.

## Préparation générale

- Installer Python 3 et créer un environnement virtuel séparé dans le dossier du projet.
- Installer les dépendances depuis le `requirements.txt` présent dans ce projet. Certains anciens TPs n'ont pas de fichier de dépendances : leur README indique les paquets nécessaires.
- Installer séparément les outils mentionnés par le TP (Docker, Kubernetes, DVC, MLflow, Prefect, Node-RED, Flutter ou Node.js).
- Créer les fichiers `.env` localement à partir des instructions du projet. Ne jamais y mettre de vraies clés dans Git.
- Les environnements, clés, bases locales, caches et sorties MLflow sont ignorés par Git. Les données et modèles fournis restent dans les dossiers de TP lorsqu'ils sont nécessaires aux exemples.

## TP 1 à 5 : environnement Python partagé

Les TP 1 à 5 utilisent **un seul environnement**, créé à la racine du dépôt :

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-tp01-05.txt    # MLflow, DVC, scikit-learn, FLAML, Orange...
cd TP0X-...                                # chaque TP se lance depuis son dossier
```

Chaque dossier contient le sujet (PDF), le code, les sorties obtenues (`reports/`), un `README.md` (commandes) et un `COMPTE_RENDU.md` (résultats et réponses aux questions).

## Projets

- [TP 1 Boîte à outils MLOps](TP01-decouverte-boite-a-outils-MLOps/README.md)
- [TP 2 Pipeline MLOps simple](TP02-pipeline-MLOps-simple/README.md)
- [TP 3 Modèles et artefacts MLflow](TP03-enregistrer-modeles-et-artefacts-MLflow/README.md)
- [TP 4 Versioning des données avec DVC](TP04-versioning-donnees-DVC/README.md)
- [TP 5 AutoML et low-code](TP05-explorer-AutoML-et-low-code/README.md)

- [TP 6 AutoML](TP06-creer-et-deployer-un-modele-AutoML_1/README.md)
- [TP 6 MLOps](TP6_MLOPS/README.md)
- [TP 7 Workflows](TP07-automatiser-les-workflows-MLOps-Windows_1/README.md)
- [TP 8 XAI](TP08-techniques-XAI_v1/README.md)
- [TP 9 Kubernetes](TP09-conteneurs-sur-Kubernetes/README.md)
- [TP 10 API REST](TP10-deployer-et-securiser-API-REST-Windows/README.md)
- [TP 11 Applications](tp11-projet/README.md)
- [Synthèse MLOps Médicaments](Tp_Synthese_MLOPS/README.md)
- [Synthèse Remboursement](TP-synthese-2-projet-remboursement/README.md)


Réalisé par : Alae Lahbichi 5IASDR4 
