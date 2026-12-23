
import pandas as pd
import numpy as np


# Fonction pour préparer les variables du modèle
def preparer_variables(df, effectifs_dci=None):

    # On fait une copie pour ne pas modifier les données originales
    data = df.copy()

    # 1. Fonction pour convertir les textes en nombres
    def convertir_nombre(colonne):
        return pd.to_numeric(
            colonne.astype(str)
            .str.strip()
            .str.replace(" ", "", regex=False)
            .str.replace(",", ".", regex=False)
            .replace({"-": np.nan, "": np.nan}),
            errors="coerce"
        )

    # 2. Préparer les variables numériques
    X = pd.DataFrame(index=data.index)

    # Conversion des prix
    X["ppv"] = convertir_nombre(data["PPV"])
    X["ph"] = convertir_nombre(data["PH"])
    X["prix_br"] = convertir_nombre(data["PRIX_BR"])

    # 3. Conversion du dosage
    X["dosage"] = convertir_nombre(data["DOSAGE1"])

    # 4. Conversion du taux de remboursement
    X["taux_remboursement"] = convertir_nombre(
        data["TAUX_REMBOURSEMENT"]
        .astype(str)
        .str.replace("%", "", regex=False)
    )

    # 5. Création de nouvelles variables

    # Différence entre le prix public et le prix hôpital
    X["difference_prix"] = X["ppv"] - X["ph"]

    # Rapport entre le prix de remboursement et le prix public
    # On évite la division par zéro
    X["ratio_remboursement"] = (
        X["prix_br"] / X["ppv"].replace(0, np.nan)
    )

    # 6. Nombre de présentations pour chaque molécule
    # Les effectifs peuvent provenir du jeu d'entraînement
    if effectifs_dci is None:
        effectifs_dci = data["DCI1"].value_counts()

    X["nombre_presentations_dci"] = (
        data["DCI1"].map(effectifs_dci).fillna(0)
    )

    # 7. Conversion de la cible
    # P = Princeps (0), G = Générique (1)
    y = data["PRINCEPS_GENERIQUE"].map({
        "P": 0,
        "G": 1
    })

    # Retourner les variables et la cible
    return X, y
