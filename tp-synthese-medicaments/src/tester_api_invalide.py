
import requests
import json


# 1. Adresse du service MLflow
url = "http://127.0.0.1:8000/invocations"


# 2. Construire une requête volontairement invalide
# La colonne obligatoire "ppv" est absente
donnees_invalides = {
    "dataframe_split": {
        "columns": [
            "ph",
            "prix_br",
            "dosage",
            "taux_remboursement",
            "difference_prix",
            "ratio_remboursement",
            "nombre_presentations_dci"
        ],
        "data": [
            [20.0, 30.0, 50.0, 70.0, 10.0, 0.5, 3.0]
        ]
    }
}


# 3. Envoyer la requête invalide
reponse = requests.post(
    url,
    json=donnees_invalides,
    timeout=30
)


# 4. Afficher la réponse du serveur
print("\n===== REQUETE INVALIDE =====")
print("Colonne volontairement absente : ppv")
print("Code HTTP :", reponse.status_code)

try:
    print(json.dumps(
        reponse.json(),
        indent=4,
        ensure_ascii=False
    ))
except ValueError:
    print(reponse.text)
