import os
import requests

url = "https://127.0.0.1:8444/v1/predict"

transaction = {
    "montant": 1800,
    "anciennete": 30,
    "freq_24h": 4,
    "nuit": 1
}

for i in range(1, 11):
    r = requests.post(
        url,
        json=transaction,
        headers={"X-API-Key": os.environ["TEST_API_KEY"]},
        verify="certs/client.pem",
        timeout=10
    )
    print(f"Requete {i} : HTTP {r.status_code}")
    if r.status_code not in (200, 429):
        print("Detail :", r.text[:300])
