
import mlflow
import mlflow.pyfunc
import pandas as pd

from mlflow.tracking import MlflowClient
from src.variables import preparer_variables


# 1. Configurer MLflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")

client = MlflowClient()

nom_modele = "medicament-generique"

version_production = "4"
version_staging = "2"


# 2. Lister les versions avec leur F1-score
print("\n===== VERSIONS DU MODELE =====")

versions = client.search_model_versions(
    f"name='{nom_modele}'"
)

for version in sorted(versions, key=lambda v: int(v.version)):

    # Récupérer le run ayant créé cette version
    run = client.get_run(version.run_id)

    f1 = run.data.metrics.get("f1")
    profondeur = run.data.params.get("max_depth")

    print(
        f"Version {version.version} | "
        f"max_depth = {profondeur} | "
        f"F1 = {f1}"
    )


# 3. Vérifier les deux versions choisies
run_prod = client.get_run(
    client.get_model_version(
        nom_modele, version_production
    ).run_id
)

run_stage = client.get_run(
    client.get_model_version(
        nom_modele, version_staging
    ).run_id
)

f1_prod = run_prod.data.metrics["f1"]
f1_stage = run_stage.data.metrics["f1"]

if f1_prod < f1_stage:
    raise ValueError(
        "La version de production n'est pas la meilleure."
    )

if min(f1_prod, f1_stage) < 0.75:
    raise ValueError(
        "Une version ne respecte pas le seuil F1."
    )


# 4. Créer les alias
print("\n===== CONFIGURATION DES ALIAS =====")

client.set_registered_model_alias(
    nom_modele,
    "production",
    version_production
)

client.set_registered_model_alias(
    nom_modele,
    "staging",
    version_staging
)

print("production -> version", version_production)
print("staging -> version", version_staging)


# 5. Ajouter une description à la version production
client.update_model_version(
    name=nom_modele,
    version=version_production,
    description=(
        "Modele de production : arbre de decision, "
        "profondeur 8, F1 = 0.7607. "
        "Entraine sur le referentiel CNOPS 2014."
    )
)

print("\nDescription de la version production ajoutee.")


# 6. Préparer un médicament réel du fichier
train = pd.read_csv("data/prepare/train.csv")
test = pd.read_csv("data/prepare/test.csv")

# Recalculer les effectifs uniquement sur le train
effectifs_dci = train["DCI1"].value_counts()

# Choisir un médicament réel dans le test
medicament = test.head(1)

X, y = preparer_variables(
    medicament,
    effectifs_dci
)

# La signature MLflow attend huit colonnes double
X = X.astype("float64")

print("\n===== MEDICAMENT CHOISI =====")
print("Nom :", medicament.iloc[0]["NOM"])
print("Classe reelle :", medicament.iloc[0]["PRINCEPS_GENERIQUE"])


# 7. Fonction de prédiction via l'alias production
def predire_production():

    # Identifier la version derrière l'alias
    version = client.get_model_version_by_alias(
        nom_modele,
        "production"
    )

    # Cette adresse reste identique même si l'alias change
    adresse = f"models:/{nom_modele}@production"

    modele = mlflow.pyfunc.load_model(adresse)

    prediction = modele.predict(X)

    print("Version utilisee :", version.version)
    print("Prediction :", int(prediction[0]))

    if int(prediction[0]) == 1:
        print("Classe predite : Generique")
    else:
        print("Classe predite : Princeps")


# 8. Prédiction avec le modèle initial de production
print("\n===== PREDICTION EN PRODUCTION =====")

predire_production()


# 9. Simuler une promotion du modèle staging
print("\n===== PROMOTION =====")

client.set_registered_model_alias(
    nom_modele,
    "production",
    version_staging
)

print("La version staging passe en production.")

try:

    # Le code de chargement reste le même
    predire_production()

finally:

    # 10. Effectuer le rollback
    print("\n===== ROLLBACK =====")

    client.set_registered_model_alias(
        nom_modele,
        "production",
        version_production
    )

    print("Retour a la version initiale.")

    predire_production()


# 11. Vérifier les alias après le rollback
print("\n===== ETAT FINAL DES ALIAS =====")

prod = client.get_model_version_by_alias(
    nom_modele,
    "production"
)

stage = client.get_model_version_by_alias(
    nom_modele,
    "staging"
)

print("production -> version", prod.version)
print("staging -> version", stage.version)

print("\nGestion du registre terminee !")
