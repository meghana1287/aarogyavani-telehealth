import requests
import datetime

BASE_URL = "http://localhost:8000/api"

def e2e_test():
    print("1. Logging in as Patient...")
    resp = requests.post(f"{BASE_URL}/auth/login", json={"email": "patient@demo.com", "password": "DemoPass123!"})
    p_token = resp.json()["access_token"]
    p_headers = {"Authorization": f"Bearer {p_token}"}
    
    print("2. Updating Patient Profile (adding height, weight, medical history)...")
    profile_data = {
        "height_cm": 175.5,
        "weight_kg": 70.2,
        "medical_history_notes": "Mild asthma",
        "allergies": ["Peanuts", "Dust"]
    }
    requests.put(f"{BASE_URL}/auth/profile/patient", headers=p_headers, json=profile_data)
    
    print("3. Analyzing Symptoms...")
    sym_resp = requests.post(f"{BASE_URL}/symptoms/analyze", headers=p_headers, json={"text": "I have severe rashes on my hands and they itch", "language": "eng"})
    sym_data = sym_resp.json()
    log_id = sym_data["log_id"]
    specialty = sym_data["recommended_specialization"]
    condition = sym_data["predicted_condition"]
    
    print("4. Fetching Doctors...")
    doc_resp = requests.get(f"{BASE_URL}/appointments/doctors?specialization={specialty}", headers=p_headers)
    doctors = doc_resp.json()
    doctor = doctors[0]
    
    print("5. Booking Appointment...")
    tomorrow = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
    app_data = {
        "doctor_id": doctor["id"],
        "appointment_time": tomorrow.isoformat(),
        "reason": "Symptoms: rashes on hands",
        "symptoms_summary": "I have severe rashes on my hands and they itch",
        "predicted_condition": condition,
        "symptom_analysis_id": log_id
    }
    app_resp = requests.post(f"{BASE_URL}/appointments", headers=p_headers, json=app_data)
    appointment_id = app_resp.json()["id"]
    
    print(f"6. Logging in as Doctor ({doctor['full_name']})...")
    # We need the doctor's email. Since it's demo data, we know the format or we can just fetch it. 
    # But wait, public profile doesn't return email! I'll query the DB directly to get email.
    import sqlite3
    conn = sqlite3.connect("telehealth.db")
    c = conn.cursor()
    c.execute("SELECT email FROM users WHERE id=?", (doctor["id"],))
    d_email = c.fetchone()[0]
    conn.close()
    
    d_resp = requests.post(f"{BASE_URL}/auth/login", json={"email": d_email, "password": "DemoPass123!"})
    d_token = d_resp.json()["access_token"]
    d_headers = {"Authorization": f"Bearer {d_token}"}
    
    print("7. Fetching Clinical Summary as Doctor...")
    summary_resp = requests.get(f"{BASE_URL}/appointments/{appointment_id}/clinical-summary", headers=d_headers)
    summary = summary_resp.json()
    
    print("--- CLINICAL SUMMARY ---")
    import json
    print(json.dumps(summary, indent=2))
    
    # Assertions
    assert summary["patient"]["height_cm"] == 175.5, "Height missing"
    assert summary["patient"]["medical_history_notes"] == "Mild asthma", "Medical history missing"
    assert "Peanuts" in summary["patient"]["allergies"], "Allergies missing"
    assert summary["ai_analysis"]["predicted_condition"] == condition, "AI Prediction missing"
    
    print("\n✅ E2E Test Passed Successfully!")

if __name__ == "__main__":
    e2e_test()
