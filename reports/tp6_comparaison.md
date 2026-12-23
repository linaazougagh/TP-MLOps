# TP 6 - Comparaison des modeles AutoML

| Critere | Manuel (TP 3) | H2O AutoML | FLAML |
|---|---|---|---|
| F1 sur le jeu test | 0.8669 | 0.8623 | 0.8359 |
| Modele retenu | Random Forest | Stacked Ensemble | LightGBM |
| Latence mediane | Non mesuree | 521.6 ms | 6.9 ms |
| Latence P95 | Non mesuree | 660.6 ms | 30.5 ms |
| Taille du modele | 16.078 Mio | 5.109 Mio | 0.042 Mio |
| Dependances | Python | Python + Java + H2O | Python + LightGBM |
| Explicabilite | Importance des variables | Complexe : plusieurs modeles | Importance des variables |

## Analyse des resultats

Le modele manuel du TP 3 presente le meilleur F1-score rapporte (0.8669).

H2O AutoML obtient un F1-score de 0.8623 avec un Stacked Ensemble.
Ce modele combine plusieurs algorithmes, mais necessite un serveur H2O
pour fonctionner avec le deploiement utilise dans ce TP.

FLAML obtient un F1-score de 0.8359 avec LightGBM.
Il presente une latence mediane de 6.9 ms, contre 521.6 ms pour H2O.
Dans ces mesures, FLAML est donc environ 75.6 fois plus rapide.

Le fichier du modele FLAML est egalement beaucoup plus petit.
Ces tailles ne comprennent pas toutes les dependances logicielles.

## Test de panne

Apres redemarrage du serveur H2O, l'API du port 8100 a retourne
une erreur HTTP 400 indiquant que le modele etait introuvable.

Le redemarrage du service MLflow sur le port 8100 a restaure
les predictions avec une reponse HTTP 200.

Le service FLAML sur le port 8101 a egalement ete redemarre
et a retourne une prediction correcte avec HTTP 200.

## Conclusion

H2O offre une bonne performance predictive, mais son architecture
de deploiement est plus complexe et depend du serveur Java.

FLAML constitue une solution legere et rapide pour une API locale.
Le choix final doit tenir compte de la qualite, de la latence,
des dependances, de la robustesse et de la maintenance.

Les scores proviennent d'experiences differentes et leur comparaison
demande de verifier l'identite des protocoles d'evaluation.
