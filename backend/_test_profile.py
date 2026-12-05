import requests

BASE_URL = "http://localhost:8001/api"

print("1. Test Registration")
resp = requests.post(f"{BASE_URL}/auth/register/patient", json={
    "email": "testpatient100@example.com",
    "password": "Password123!",
    "full_name": "Test Patient",
    "preferred_language": "eng"
})
print("Registration Response:", resp.status_code)
data = resp.json()
token = data["access_token"]
headers = {"Authorization": f"Bearer {token}"}

print("\n2. Test Profile Update (Setup)")
profile_payload = {
    "full_name": "Test Patient Updated",
    "date_of_birth": "1990-01-01",
    "gender": "Male",
    "height_cm": 180.5,
    "weight_kg": 75.0,
    "blood_group": "A+",
    "medical_history_notes": "None",
    "allergies": ["Dust"]
}
resp = requests.put(f"{BASE_URL}/auth/profile/patient", json=profile_payload, headers=headers)
print("Profile Update Response:", resp.status_code)

print("\n3. Log out and log back in")
resp = requests.post(f"{BASE_URL}/auth/login", json={
    "email": "testpatient100@example.com",
    "password": "Password123!"
})
print("Login Response:", resp.status_code)
token = resp.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

print("\n4. Verify saved info")
resp = requests.get(f"{BASE_URL}/auth/me", headers=headers)
user_data = resp.json()
print("Saved Info:")
print(f"Name: {user_data['full_name']}")
profile = user_data['patient_profile']
print(f"Height: {profile['height_cm']}")
print(f"Weight: {profile['weight_kg']}")
print(f"Allergies: {profile['allergies']}")

# Negative testing: Invalid height/weight
resp = requests.put(f"{BASE_URL}/auth/profile/patient", json={
    "height_cm": -10,
    "weight_kg": 0
}, headers=headers)
print("\nNegative Test (height -10, weight 0) Response:", resp.status_code)
print("Error:", resp.json())
