
import pandas as pd
import yaml
from pathlib import Path
from sklearn.model_selection import train_test_split


# 1. Lire les paramètres du fichier YAML
with open("params.yaml", "r", encoding="utf-8") as f:
    params = yaml.safe_load(f)

fichier = params["donnees"]["fichier"]
test_size = params["donnees"]["test_size"]
random_state = params["donnees"]["random_state"]


# 2. Charger le fichier Excel
df = pd.read_excel(fichier, engine="openpyxl")

print("\n===== CHARGEMENT DES DONNEES =====")
print("Fichier :", fichier)
print("Nombre de lignes :", len(df))
print("Nombre de colonnes :", df.shape[1])


# 3. Séparer les données en train et test
train, test = train_test_split(
    df,
    test_size=test_size,
    random_state=random_state
)


# 4. Créer le dossier de sortie
dossier = Path("data/prepare")
dossier.mkdir(parents=True, exist_ok=True)


# 5. Enregistrer les données au format CSV
train.to_csv(dossier / "train.csv", index=False)
test.to_csv(dossier / "test.csv", index=False)


# 6. Vérifier les résultats
print("\n===== PREPARATION TERMINEE =====")
print("Lignes d'entrainement :", len(train))
print("Lignes de test :", len(test))

print("\nFichiers generes :")
print(dossier / "train.csv")
print(dossier / "test.csv")
