# Fiche modele - detection-fraude (Random Forest)

## Usage prevu
Signaler les transactions suspectes pour verification humaine.

## Usages exclus
Blocage definitif sans revue humaine.
Decision automatique d'octroi de credit.

## Donnees
Dataset transactions.csv : 5000 transactions.
Taux de fraude : 11.36 %.
Variables : montant, anciennete, freq_24h, nuit.

## Performances
F1-score : 0.8636.
Precision et rappel : a documenter depuis les metriques du modele.

## Explicabilite
Techniques : SHAP, LIME, PDP et ICE.

Pour Mme Benali :
P(fraude) = 0.6738.
Principaux facteurs SHAP :
- Nuit : +0.2977
- Montant : +0.1666

## Equite
Groupes fictifs A et B.
Taux de fausses alertes :
- Groupe A : 1.08 %
- Groupe B : 2.13 %

## Alternatives interpretables
Regression logistique avec log(montant) : F1 = 0.8593.
EBM : F1 = 0.8538.

## Limites connues
- Dataset utilise pour un exercice pedagogique.
- Risque de fuite de donnees si des informations futures sont utilisees.
- Difference de taux de fausses alertes entre groupes fictifs.
- Explications LIME sensibles aux tirages aleatoires.
- Probabilites non verifiees comme etant calibrees.
- Validation necessaire avant toute utilisation reelle.
- Une prediction de fraude ne constitue pas une preuve de fraude.

## Revue
Revue humaine requise pour les transactions signalees.
Reevaluation du modele prevue dans 6 mois.
