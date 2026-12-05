import os
import requests

r = requests.post(
    "https://localhost:8443/v1/predict",
    json={
        "montant": "abc",
        "anciennete": 30,
        "freq_24h": 4,
        "nuit": 1
    },
    headers={"X-API-Key": os.environ["TEST_API_KEY"]},
    verify="certs/client.pem",
    timeout=15
)

print("Code HTTP :", r.status_code)
print("Taille de la reponse :", len(r.content), "octets")
print("Debut de la reponse :")
print(r.text[:500])
