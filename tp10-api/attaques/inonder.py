"""Teste la limitation du nombre de requetes sur une API locale."""

import sys
from collections import Counter

import requests

URL = sys.argv[1]
CLE = sys.argv[2]

transaction = {
    "montant": 1800,
    "anciennete": 30,
    "freq_24h": 4,
    "nuit": 1
}

resultats = Counter()

for i in range(100):
    try:
        r = requests.post(
            URL,
            json=transaction,
            headers={"X-API-Key": CLE},
            timeout=10,
            verify="certs/client.pem"
        )
        resultats[r.status_code] += 1
    except requests.exceptions.RequestException as e:
        resultats[type(e).__name__] += 1

print("Resultats sur 100 requetes :")
for code, nombre in sorted(resultats.items(), key=lambda x: str(x[0])):
    print(f"  {code} : {nombre}")
