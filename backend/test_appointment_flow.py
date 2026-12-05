import requests
import datetime

BASE_URL = "http://localhost:8000/api"

def test_flow():
    print("1. Logging in...")
    resp = requests.post(f"{BASE_URL}/auth/login", json={"email": "patient@demo.com", "password": "DemoPass123!"})
    if resp.status_code != 200:
        print("Login failed!", resp.text)
        return
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    print("2. Analyzing symptoms...")
    symptom_resp = requests.post(f"{BASE_URL}/symptoms/analyze", headers=headers, json={"text": "rashes on hands", "language": "eng"})
    symptom_data = symptom_resp.json()
    print("  -> Predicted Condition:", symptom_data.get("predicted_condition"))
    
    specialty = symptom_data.get("recommended_specialization")
    log_id = symptom_data.get("log_id")
    print("  -> Recommended Specialization:", specialty)
    print("  -> Log ID:", log_id)
    
    print("3. Fetching available doctors...")
    doc_resp = requests.get(f"{BASE_URL}/appointments/doctors?specialization={specialty}", headers=headers)
    doctors = doc_resp.json()
    print(f"  -> Found {len(doctors)} doctors matching '{specialty}'.")
    if not doctors:
        print("  -> Fetching ALL doctors instead.")
        doc_resp = requests.get(f"{BASE_URL}/appointments/doctors", headers=headers)
        doctors = doc_resp.json()
        print(f"  -> Found {len(doctors)} doctors total.")
        
    doc = doctors[0]
    print(f"  -> Selected Doctor: {doc['full_name']} ({doc['specialization']}) - Rating: {doc['rating']} - Hospital: {doc['hospital_clinic']}")
    
    print("4. Booking appointment...")
    # Book for tomorrow at 10 AM
    tomorrow = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)
    tomorrow = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0)
    
    booking_data = {
        "doctor_id": doc["id"],
        "appointment_time": tomorrow.isoformat(),
        "reason": "Symptoms: rashes on hands",
        "symptoms_summary": "rashes on hands",
        "predicted_condition": symptom_data.get("predicted_condition"),
        "symptom_analysis_id": log_id
    }
    
    book_resp = requests.post(f"{BASE_URL}/appointments", headers=headers, json=booking_data)
    
    if book_resp.status_code == 201:
        print("  -> SUCCESS! Appointment booked.")
        print(book_resp.json())
    else:
        print("  -> FAILED to book appointment:", book_resp.text)

if __name__ == "__main__":
    test_flow()
