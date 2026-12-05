import requests
import json
import datetime

def test_booking_flow():
    base_url = "http://localhost:8001/api"
    
    # 1. Login as patient
    login_data = {
        "email": "patient@demo.com",
        "password": "DemoPass123!"
    }
    resp = requests.post(f"{base_url}/auth/login", json=login_data)
    if resp.status_code != 200:
        print("Login failed:", resp.text)
        return
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. Get doctors
    print("\nFetching doctors...")
    resp = requests.get(f"{base_url}/appointments/doctors", headers=headers)
    if resp.status_code != 200:
        print("Failed to get doctors:", resp.text)
        return
    doctors = resp.json()
    print(f"Found {len(doctors)} doctors.")
    if not doctors:
        return
        
    doc = doctors[0]
    print(f"Selecting {doc['full_name']} ({doc['specialization']})")
    
    # 3. Book appointment
    print("\nBooking appointment...")
    tomorrow = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=2)
    booking_data = {
        "doctor_id": doc["id"],
        "appointment_time": tomorrow.isoformat(),
        "reason": "Test reason",
        "symptoms_summary": "I have a headache.",
        "predicted_condition": "Migraine"
    }
    resp = requests.post(f"{base_url}/appointments", json=booking_data, headers=headers)
    print("Booking status:", resp.status_code)
    print(json.dumps(resp.json(), indent=2))
    
    # 4. Check doctor dashboard
    print("\nChecking doctor dashboard...")
    doc_login = {
        "email": "ananya@demo.com",
        "password": "DemoPass123!"
    }
    doc_resp = requests.post(f"{base_url}/auth/login", json=doc_login)
    if doc_resp.status_code != 200:
        print("Doctor login failed for Ananya:", doc_resp.text)
        # Try finding the exact email for doc[id] if not Ananya
        return
        
    doc_token = doc_resp.json()["access_token"]
    doc_headers = {"Authorization": f"Bearer {doc_token}"}
    dash_resp = requests.get(f"{base_url}/dashboard/doctor", headers=doc_headers)
    print("Dashboard status:", dash_resp.status_code)
    
    if dash_resp.status_code == 200:
        dash_data = dash_resp.json()
        print("Triage queue length:", len(dash_data.get("triage_queue", [])))
        if dash_data.get("triage_queue"):
            print("First triage item:", json.dumps(dash_data["triage_queue"][0], indent=2))

if __name__ == "__main__":
    test_booking_flow()
