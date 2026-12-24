
import sys
import json
import yaml
import joblib
import subprocess
import mlflow
import mlflow.sklearn
import pandas as pd

from mlflow.models import infer_signature
from src.variables import preparer_variables


# 1. Charger les paramètres depuis params.yaml
with open("params.yaml", "r", encoding="utf-8") as f:
    params = yaml.safe_load(f)

algorithme = params["modele"]["algorithme"]
seuil_f1 = params["validation"]["seuil_f1"]
experience = params["mlflow"]["experience"]
nom_modele = params["mlflow"]["nom_modele"]


# 2. Configurer MLflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment(experience)


# 3. Fonction pour exécuter une étape du pipeline
def executer_etape(nom, script):

    print(f"\n===== ETAPE : {nom} =====", flush=True)

    # Créer un run enfant dans MLflow
    with mlflow.start_run(run_name=nom, nested=True):

        # Exécuter le script avec le même Python
        subprocess.run(
            [sys.executable, script],
            check=True
        )

        # Identifier l'étape
        mlflow.set_tag("etape", nom)

        # Enregistrer les fichiers générés
        if nom == "preparation":
            mlflow.log_artifact("data/prepare/train.csv")
            mlflow.log_artifact("data/prepare/test.csv")

        elif nom == "entrainement":
            mlflow.log_artifact("models/modele.joblib")

        elif nom == "evaluation":
            mlflow.log_artifact("reports/metrics.json")
            mlflow.log_artifact(
                "reports/matrice_confusion.png"
            )


# 4. Démarrer le pipeline avec un run parent
print("\n===== DEMARRAGE DU PIPELINE =====", flush=True)

with mlflow.start_run(
    run_name=f"pipeline_{algorithme}"
) as parent:

    print("Run parent :", parent.info.run_id, flush=True)

    # 5. Enregistrer les paramètres sur le run parent
    parametres_mlflow = {
        "algorithme": algorithme,
        "test_size": params["donnees"]["test_size"],
        "random_state": params["donnees"]["random_state"],
        "seuil_f1": seuil_f1
    }

    # Ajouter les hyperparamètres du modèle choisi
    if algorithme == "arbre_decision":
        parametres_mlflow["max_depth"] = (
            params["modele"]["arbre_decision"]["max_depth"]
        )

    elif algorithme == "regression_logistique":
        parametres_mlflow["max_iter"] = (
            params["modele"]["regression_logistique"]["max_iter"]
        )

    mlflow.log_params(parametres_mlflow)

    # Ajouter les tags
    mlflow.set_tags({
        "source": "CNOPS - Open Data Maroc",
        "fichier_source": params["donnees"]["fichier"],
        "type_execution": "pipeline_medicaments"
    })


    # 6. Exécuter les trois étapes
    executer_etape("preparation", "src/preparer.py")

    executer_etape("entrainement", "src/entrainer.py")

    executer_etape("evaluation", "src/evaluer.py")


    # 7. Charger les métriques calculées
    with open("reports/metrics.json", "r", encoding="utf-8") as f:
        metriques = json.load(f)

    f1 = metriques["f1"]


    # 8. Enregistrer les métriques sur le run parent
    mlflow.log_metrics(metriques)

    # Enregistrer les artefacts sur le run parent
    mlflow.log_artifact("reports/matrice_confusion.png")
    mlflow.log_artifact("reports/metrics.json")
    mlflow.log_artifact("params.yaml")


    # 9. Vérifier la règle de validation
    print("\n===== VALIDATION =====", flush=True)
    print("F1-score :", f1, flush=True)
    print("Seuil minimum :", seuil_f1, flush=True)


    # 10. Refuser le modèle si son F1 est insuffisant
    if f1 < seuil_f1:

        mlflow.set_tags({
            "validation": "refuse",
            "motif_refus": "F1 inferieur au seuil"
        })

        print("\nMODELE REFUSE", flush=True)
        print(
            "Aucun enregistrement dans le registre.",
            flush=True
        )

        # L'exception provoque un code de sortie non nul
        # et marque le run parent en échec
        raise RuntimeError(
            f"Modele refuse : F1 {f1} < {seuil_f1}"
        )


    # 11. Accepter le modèle si son F1 est suffisant
    else:

        # Charger le modèle enregistré par entrainer.py
        contenu = joblib.load("models/modele.joblib")

        modele = contenu["modele"]
        effectifs_dci = contenu["effectifs_dci"]

        # Charger les données d'entraînement
        train = pd.read_csv("data/prepare/train.csv")

        # Recréer les huit variables numériques
        X_train, _ = preparer_variables(
            train,
            effectifs_dci
        )

        # Préparer un exemple pour la signature MLflow
        # float64 permet de gérer les valeurs numériques manquantes
        exemple = X_train.head(5).astype("float64")

        signature = infer_signature(
            exemple,
            modele.predict(exemple)
        )

        # 12. Journaliser et enregistrer le modèle dans MLflow
        # Les types autorisés proviennent de notre propre modèle
        mlflow.sklearn.log_model(
            sk_model=modele,
            name="modele",
            signature=signature,
            input_example=exemple,
            registered_model_name=nom_modele,
            skops_trusted_types=[
                "numpy.dtype",
                "sklearn.tree._tree.Tree"
            ]
        )

        # Ajouter les tags seulement après l'enregistrement
        mlflow.set_tags({
            "validation": "accepte",
            "modele_enregistre": nom_modele
        })

        print("\nMODELE ACCEPTE", flush=True)
        print(
            "Modele enregistre dans MLflow :",
            nom_modele,
            flush=True
        )


# 13. Fin du pipeline
print("\n===== PIPELINE TERMINE AVEC SUCCES =====")
