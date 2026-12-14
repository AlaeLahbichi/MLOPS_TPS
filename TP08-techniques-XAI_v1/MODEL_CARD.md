# Fiche modele - detection-fraude (foret du TP 3)
## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.
## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.
## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4.
## Performances (test, 1 250 transactions)
F1 0.8162 - precision 0.8952 - rappel 0.7500.
## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : anciennete, puis freq_24h, montant, nuit.
## Equite (groupe A/B fictif du TP)
Fausses alertes : A 0,64 % ; B 2,50 %. Variable proxy identifiee : anciennete.
## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8489. EBM : F1 0.8448. Boosting monotone : F1 0.8643.
## Limites connues
A COMPLETER par le binome.
## Revue
Auteurs : ... - revue prevue dans 6 mois.
