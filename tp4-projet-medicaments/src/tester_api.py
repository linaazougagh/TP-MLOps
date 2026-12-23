
import pandas as pd
import json
import joblib
import requests

from variables import preparer_variables


# 1. Charger les médicaments de test
test = pd.read_csv("data/prepare/test.csv")

# 2. Choisir un générique et un princeps réels
generique = test[test["PRINCEPS_GENERIQUE"] == "G"].head(1)
princeps = test[test["PRINCEPS_GENERIQUE"] == "P"].head(1)

medicaments = pd.concat([generique, princeps])

print("\n===== MEDICAMENTS CHOISIS =====")
print(medicaments[["NOM", "PRINCEPS_GENERIQUE"]].to_string(index=False))


# 3. Récupérer les effectifs DCI calculés sur le train
contenu = joblib.load("models/modele.joblib")
effectifs_dci = contenu["effectifs_dci"]

# 4. Préparer les 8 variables du modèle
X, y = preparer_variables(medicaments, effectifs_dci)

# La signature du modèle attend des nombres décimaux
X = X.astype("float64")

# 5. Construire la requête HTTP
donnees = {
    "dataframe_split": {
        "columns": X.columns.tolist(),
        "data": X.where(pd.notna(X), None).astype(object).values.tolist()
    }
}

# 6. Envoyer la requête au serveur MLflow
url = "http://127.0.0.1:8000/invocations"

reponse = requests.post(
    url,
    json=donnees,
    timeout=30
)

print("\n===== REPONSE DU SERVEUR =====")
print("Code HTTP :", reponse.status_code)

try:
    print(json.dumps(reponse.json(), indent=4, ensure_ascii=False))
except ValueError:
    print(reponse.text)
