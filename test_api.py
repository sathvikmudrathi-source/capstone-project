import requests

BASE = "http://127.0.0.1:5000"

print(requests.get(f"{BASE}/api/health").json())
print(requests.get(f"{BASE}/api/crimes?page=1&per_page=5").json())
