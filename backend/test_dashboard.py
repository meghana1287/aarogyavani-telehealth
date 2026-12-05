import urllib.request
import urllib.parse
import json

base_url = "http://127.0.0.1:8000/api"

def request(method, path, data=None, token=None):
    req = urllib.request.Request(base_url + path, method=method)
    if data:
        req.data = json.dumps(data).encode('utf-8')
        req.add_header('Content-Type', 'application/json')
    if token:
        req.add_header('Authorization', f'Bearer {token}')
    
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        print(f"Error {e.code}: {e.read().decode()}")
        return None

# Register patient
print("Registering...")
patient_data = {
    "full_name": "Test Dashboard Patient",
    "email": "dashpatient@test.com",
    "password": "SecurePass123!",
    "preferred_language": "eng"
}
req1 = request("POST", "/auth/register/patient", patient_data)
# Ignore if already registered

# Login
print("Logging in...")
login_data = {
    "email": "dashpatient@test.com",
    "password": "SecurePass123!"
}
res = request("POST", "/auth/login", login_data)
if not res:
    print("Login failed")
    exit(1)

token = res['access_token']
print("Got token.")

# Fetch dashboard
print("Fetching patient dashboard...")
dash = request("GET", "/dashboard/patient", token=token)
print(json.dumps(dash, indent=2))
