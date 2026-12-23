
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from variables import preparer_variables

# 1. Charger le fichier Excel
fichier = Path("data/brut/ref-des-medicaments-cnops-2014.xlsx")
df = pd.read_excel(fichier, engine="openpyxl")

# 2. Séparer les données : 75% train et 25% test
train, test = train_test_split(
    df,
    test_size=0.25,
    random_state=42
)

# 3. Compter les présentations par molécule
# On utilise uniquement les données d'entraînement
effectifs_dci = train["DCI1"].value_counts()

# 4. Préparer les variables numériques
X_train, y_train = preparer_variables(train, effectifs_dci)
X_test, y_test = preparer_variables(test, effectifs_dci)

# 5. Afficher les résultats du découpage
print("\n===== DECOUPAGE DES DONNEES =====")
print("Lignes d'entraînement :", len(train))
print("Lignes de test :", len(test))
print("Nombre de variables :", X_train.shape[1])

print("\n===== CLASSES TRAIN =====")
print(y_train.value_counts())

print("\n===== CLASSES TEST =====")
print(y_test.value_counts())

print("\n===== VALEURS MANQUANTES TRAIN =====")
print(X_train.isna().sum())

# 6. Remplacer les valeurs manquantes par la médiane
imputer = SimpleImputer(strategy="median")

# Calculer les médianes uniquement sur le train
X_train = pd.DataFrame(
    imputer.fit_transform(X_train),
    columns=X_train.columns,
    index=X_train.index
)

# Appliquer les mêmes médianes aux données de test
X_test = pd.DataFrame(
    imputer.transform(X_test),
    columns=X_test.columns,
    index=X_test.index
)

# 7. Vérifier les données après traitement
print("\n===== APRES IMPUTATION =====")

print("Valeurs manquantes train :", X_train.isna().sum().sum())
print("Valeurs manquantes test :", X_test.isna().sum().sum())

print("Dimensions train :", X_train.shape)
print("Dimensions test :", X_test.shape)

print("\nPréparation terminée !")
