
import pandas as pd
from pathlib import Path

# 1. Charger le fichier CSV du professeur
fichier = next(Path("data/brut").glob("*.csv"))

df = pd.read_csv(
    fichier,
    sep=";",
    encoding="cp1252"
)

# 2. Afficher les dimensions
print("\n===== DIMENSIONS =====")
print("Nombre de lignes :", df.shape[0])
print("Nombre de colonnes :", df.shape[1])

# 3. Afficher les colonnes
print("\n===== COLONNES =====")
print(df.columns.tolist())

# 4. Afficher les premières lignes
print("\n===== APERCU DES DONNEES =====")
print(df.head())

# 5. Vérifier les valeurs manquantes
print("\n===== VALEURS MANQUANTES =====")
print(df.isnull().sum())

# 6. Répartition des princeps et génériques
print("\n===== PRINCEPS ET GENERIQUES =====")
print(df["PRINCEPS_GENERIQUE"].value_counts())

# 7. Répartition des taux de remboursement
print("\n===== TAUX DE REMBOURSEMENT =====")
print(df["TAUX_REMBOURSEMENT"].value_counts())

# 8. Convertir le prix public en nombre
prix = pd.to_numeric(
    df["PPV"].astype(str)
    .str.replace(",", ".", regex=False)
    .str.replace(" ", "", regex=False),
    errors="coerce"
)

# 9. Afficher les statistiques du prix public
print("\n===== STATISTIQUES DU PRIX PUBLIC =====")
print(prix.describe())

# 10. Afficher le nombre de molécules différentes
print("\n===== MOLECULES DIFFERENTES =====")
print("Nombre de DCI :", df["DCI1"].nunique())
