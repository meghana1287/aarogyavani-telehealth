import urllib.request
import json
r = urllib.request.urlopen("http://127.0.0.1:8000/api/health")
data = json.loads(r.read())
print("Health check:", data)
assert data["status"] == "healthy", f"Expected healthy, got {data}"
print("Backend is live!")
