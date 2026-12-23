
import pandas as pd
import numpy as np
from pathlib import Path
from variables import preparer_variables

# 1. Charger les données
fichier = Path("data/brut/ref-des-medicaments-cnops-2014.xlsx")
df = pd.read_excel(fichier, engine="openpyxl")

# 2. Préparer les variables numériques
X, y = preparer_variables(df)

# 3. Vérifier les dimensions
print("\n===== DIMENSIONS =====")
print("Nombre de médicaments :", len(df))
print("Nombre de variables :", X.shape[1])

# 4. Vérifier les valeurs manquantes
print("\n===== VALEURS MANQUANTES =====")
print(X.isna().sum())

# 5. Vérifier les valeurs infinies
print("\n===== VALEURS INFINIES =====")
print(np.isinf(X.to_numpy()).sum())

# 6. Vérifier les doublons
print("\n===== DOUBLONS =====")
print("Nombre de lignes dupliquées :", df.duplicated().sum())

# 7. Vérifier les classes
print("\n===== CLASSES =====")
print(y.value_counts())

print("\nVérification terminée !")
