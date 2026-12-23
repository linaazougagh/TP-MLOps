
import pandas as pd
import time
import mlflow

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import f1_score, precision_score, recall_score

from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import GradientBoostingClassifier

from variables import preparer_variables


# 1. Charger le fichier Excel
fichier = Path("data/brut/ref-des-medicaments-cnops-2014.xlsx")
df = pd.read_excel(fichier, engine="openpyxl")

print("Fichier utilise :", fichier.name)
print("Dimensions :", df.shape)

# 2. Séparer les données : 75% train et 25% test
train, test = train_test_split(
    df,
    test_size=0.25,
    random_state=42
)

# 3. Préparer les variables numériques
# Les effectifs sont calculés uniquement sur le train
effectifs_dci = train["DCI1"].value_counts()

X_train, y_train = preparer_variables(train, effectifs_dci)
X_test, y_test = preparer_variables(test, effectifs_dci)

# 4. Définir les quatre algorithmes
modeles = {
    "Regression_Logistique": make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        LogisticRegression(max_iter=2000)
    ),

    "KNN": make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        KNeighborsClassifier(n_neighbors=5)
    ),

    "Arbre_Decision": make_pipeline(
        SimpleImputer(strategy="median"),
        DecisionTreeClassifier(max_depth=10, random_state=42)
    ),

    "Gradient_Boosting": make_pipeline(
        SimpleImputer(strategy="median"),
        GradientBoostingClassifier(
            n_estimators=100,
            random_state=42
        )
    )
}

# 5. Configurer MLflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("medicaments-exploration")

# 6. Comparer les modèles
resultats = []

for nom, modele in modeles.items():

    print("\n===== ", nom, " =====")

    with mlflow.start_run(run_name=nom + "_Excel"):

        # Mesurer le temps d'entraînement
        debut = time.time()

        # Entraîner le modèle
        modele.fit(X_train, y_train)

        duree = time.time() - debut

        # Prédire sur les données de test
        predictions = modele.predict(X_test)

        # Calculer les métriques
        f1 = f1_score(y_test, predictions, pos_label=1)
        precision = precision_score(
            y_test, predictions, pos_label=1, zero_division=0
        )
        rappel = recall_score(
            y_test, predictions, pos_label=1, zero_division=0
        )

        # Enregistrer les paramètres
        mlflow.log_params({
            "algorithme": nom,
            "nombre_variables": X_train.shape[1],
            "test_size": 0.25,
            "random_state": 42
        })

        # Enregistrer les métriques
        mlflow.log_metrics({
            "f1": f1,
            "precision": precision,
            "recall": rappel,
            "duree_entrainement": duree
        })

        # Ajouter les tags
        mlflow.set_tags({
            "jeu_de_donnees": "Referentiel medicaments 2014",
            "source": "CNOPS - Open Data Maroc",
            "format_fichier": "Excel",
            "fichier_source": fichier.name
        })

        # Afficher les résultats
        print("F1-score :", round(f1, 4))
        print("Precision :", round(precision, 4))
        print("Rappel :", round(rappel, 4))
        print("Duree :", round(duree, 2), "secondes")

        # Conserver les résultats pour la comparaison
        resultats.append({
            "Algorithme": nom,
            "F1": round(f1, 4),
            "Precision": round(precision, 4),
            "Rappel": round(rappel, 4),
            "Duree": round(duree, 2)
        })

# 7. Afficher le tableau comparatif
tableau = pd.DataFrame(resultats)
tableau = tableau.sort_values(by="F1", ascending=False)

print("\n===== COMPARAISON FINALE =====")
print(tableau.to_string(index=False))

# 8. Afficher le meilleur algorithme
print("\nMeilleur algorithme :", tableau.iloc[0]["Algorithme"])
print("Meilleur F1 :", tableau.iloc[0]["F1"])
