import requests, json

base = "https://api.minework.net"

r = requests.get(f"{base}/api/public/v1/stats", timeout=15)
print("Stats:", json.dumps(r.json(), indent=2))

for path in ["/api/public/v1/validators", "/api/public/v1/validator-set", "/api/public/v1/leaderboard", "/api/public/v1/validators/leaderboard", "/api/public/v1/validators/top"]:
    try:
        r = requests.get(f"{base}{path}", timeout=10)
        print(f"\n{path}: {r.status_code} {r.text[:800]}")
    except Exception as e:
        print(f"\n{path}: Error {e}")
