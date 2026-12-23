import requests

for origine in [
    "http://localhost:8081",
    "http://localhost:8082",
    "http://localhost:9999",
]:
    r = requests.options(
        "http://localhost:8000/v1/predict",
        timeout=5,
        headers={
            "Origin": origine,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,x-api-key",
        },
    )
    autorisee = r.headers.get("access-control-allow-origin") == origine
    print(
        f"{origine:24} -> {r.status_code} "
        f"{'autorisee' if autorisee else 'REFUSEE'}"
    )
