
import pandas as pd
import yaml
import joblib

from pathlib import Path
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression

from variables import preparer_variables


# 1. Charger les paramètres
with open("params.yaml", "r", encoding="utf-8") as f:
    params = yaml.safe_load(f)

nom_algorithme = params["modele"]["algorithme"]


# 2. Charger les données d'entraînement
train = pd.read_csv("data/prepare/train.csv")

print("\n===== ENTRAINEMENT =====")
print("Nombre de lignes :", len(train))
print("Algorithme choisi :", nom_algorithme)


# 3. Préparer les variables numériques
# Les effectifs DCI sont calculés sur le train uniquement
effectifs_dci = train["DCI1"].value_counts()

X_train, y_train = preparer_variables(train, effectifs_dci)


# 4. Choisir l'algorithme depuis params.yaml
if nom_algorithme == "arbre_decision":

    max_depth = params["modele"]["arbre_decision"]["max_depth"]

    modele = make_pipeline(
        SimpleImputer(strategy="median"),
        DecisionTreeClassifier(
            max_depth=max_depth,
            random_state=params["donnees"]["random_state"]
        )
    )

elif nom_algorithme == "regression_logistique":

    max_iter = params["modele"]["regression_logistique"]["max_iter"]

    modele = make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        LogisticRegression(max_iter=max_iter)
    )

else:
    raise ValueError("Algorithme non reconnu : " + nom_algorithme)


# 5. Entraîner le modèle
modele.fit(X_train, y_train)


# 6. Créer le dossier des modèles
dossier = Path("models")
dossier.mkdir(parents=True, exist_ok=True)


# 7. Sauvegarder le modèle et les effectifs DCI
joblib.dump(
    {
        "modele": modele,
        "effectifs_dci": effectifs_dci
    },
    dossier / "modele.joblib"
)


# 8. Afficher le résultat
print("Nombre de variables :", X_train.shape[1])
print("Modèle enregistré dans : models/modele.joblib")
print("Entraînement terminé !")
