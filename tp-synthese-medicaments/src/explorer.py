
import pandas as pd
from pathlib import Path

# 1. Charger le fichier Excel du professeur
fichier = Path("data/brut/ref-des-medicaments-cnops-2014.xlsx")

df = pd.read_excel(fichier, engine="openpyxl")

# 2. Afficher les dimensions
print("\n===== DIMENSIONS =====")
print("Nombre de lignes :", df.shape[0])
print("Nombre de colonnes :", df.shape[1])

# 3. Afficher la liste des colonnes
print("\n===== COLONNES =====")
print(df.columns.tolist())

# 4. Afficher les cinq premières lignes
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

# 8. Convertir les prix publics en nombres
prix = pd.to_numeric(
    df["PPV"].astype(str)
    .str.strip()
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

# 11. Identifier les prix non convertis
print("\n===== PRIX NON CONVERTIS =====")

prix_invalides = df.loc[prix.isna(), "PPV"]

print("Nombre de prix non convertis :", len(prix_invalides))

print("\nExemples de valeurs :")
print(prix_invalides.head(20).to_string(index=False))

# 12. Vérifier la médiane du prix public
print("\n===== VERIFICATION DU POINT DE CONTROLE =====")

prix_avec_zero = prix.fillna(0)

print("Prix manquants :", prix.isna().sum())
print("Médiane sans remplacement :", prix.median())
print("Médiane avec remplacement par 0 :", prix_avec_zero.median())
print("Prix maximum :", prix.max())

# 13. Bilan de l'exploration
print("\n===== BILAN DE L'EXPLORATION =====")
print("Nombre total de médicaments :", len(df))
print("Nombre de colonnes :", len(df.columns))
print("Nombre de molécules différentes :", df["DCI1"].nunique())
print("Exploration terminée !")
