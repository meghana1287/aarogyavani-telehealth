import requests
import json
import time
from datetime import datetime, timedelta, timezone

BASE_URL = "http://127.0.0.1:8001/api"

def print_result(step, success, msg=""):
    status = "PASS" if success else "FAIL"
    print(f"{status} - {step} {msg}")

def run_tests():
    print("--- Starting End-to-End API Integration Tests ---")
    
    # 1. Patient Registration
    register_payload = {
        "email": f"patient_{int(time.time())}@demo.com",
        "password": "E2ePassword123!",
        "role": "patient",
        "full_name": "E2E Test Patient",
        "phone": "1234567890",
        "preferred_language": "eng",
        "blood_group": "A+",
        "emergency_contact_name": "Wife",
        "emergency_contact_phone": "9999999999"
    }
    r = requests.post(f"{BASE_URL}/auth/register/patient", json=register_payload)
    if r.status_code == 201:
        print_result("Patient Registration", True)
    else:
        print_result("Patient Registration", False, r.text)
        return

    # 2. Patient Login
    login_payload = {
        "email": register_payload["email"],
        "password": "E2ePassword123!"
    }
    r = requests.post(f"{BASE_URL}/auth/login", json=login_payload)
    if r.status_code == 200:
        print_result("Patient Login", True)
        patient_token = r.json()["access_token"]
    else:
        print_result("Patient Login", False, r.text)
        return

    # 3. Doctor Registration & Login
    doc_register_payload = {
        "email": f"doctor_{int(time.time())}@demo.com",
        "password": "E2ePassword123!",
        "role": "doctor",
        "full_name": "E2E Doctor",
        "phone": "9999999999",
        "preferred_language": "eng",
        "license_number": f"DOC-{int(time.time())}",
        "specialization": "General",
        "languages_spoken": ["eng"]
    }
    r = requests.post(f"{BASE_URL}/auth/register/doctor", json=doc_register_payload)
    if r.status_code == 201:
        print_result("Doctor Registration", True)
    else:
        print_result("Doctor Registration", False, r.text)
        return

    doctor_login_payload = {
        "email": doc_register_payload["email"],
        "password": "E2ePassword123!"
    }
    r = requests.post(f"{BASE_URL}/auth/login", json=doctor_login_payload)
    if r.status_code == 200:
        print_result("Doctor Login", True)
        doctor_token = r.json()["access_token"]
    else:
        print_result("Doctor Login", False, r.text)
        return
        
    # 4. Patient Dashboard Data
    r = requests.get(f"{BASE_URL}/dashboard/patient", headers={"Authorization": f"Bearer {patient_token}"})
    if r.status_code == 200:
        print_result("Patient Dashboard", True)
    else:
        print_result("Patient Dashboard", False, r.text)

    # 5. Doctor Dashboard Data
    r = requests.get(f"{BASE_URL}/dashboard/doctor", headers={"Authorization": f"Bearer {doctor_token}"})
    if r.status_code == 200:
        print_result("Doctor Dashboard", True)
    else:
        print_result("Doctor Dashboard", False, r.text)

    # 6. Appointment Booking (Fetch available doctors first)
    r = requests.get(f"{BASE_URL}/appointments/doctors", headers={"Authorization": f"Bearer {patient_token}"})
    doctors = r.json()
    if r.status_code == 200 and len(doctors) > 0:
        doc_id = doctors[0]["id"]
        appt_time = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
        
        appt_payload = {
            "doctor_id": doc_id,
            "appointment_time": appt_time,
            "reason": "Regular checkup"
        }
        r2 = requests.post(f"{BASE_URL}/appointments", json=appt_payload, headers={"Authorization": f"Bearer {patient_token}"})
        if r2.status_code == 201:
            print_result("Appointment Booking", True)
        else:
            print_result("Appointment Booking", False, r2.text)
    else:
        print_result("Appointment Booking (Fetch Doctors)", False, r.text)

    # 7. Symptom Analysis
    symptom_payload = {
        "text": "I have a mild fever and headache",
        "language": "en"
    }
    r = requests.post(f"{BASE_URL}/symptoms/analyze", json=symptom_payload, headers={"Authorization": f"Bearer {patient_token}"})
    if r.status_code == 200:
        print_result("Symptom Analysis", True)
    else:
        print_result("Symptom Analysis", False, r.text)

    # 8. Chatbot (requires GEMINI_API_KEY, may fallback if empty, but should return 200)
    chat_payload = {
        "message": "Hello, I am testing the chatbot.",
        "language": "English"
    }
    r = requests.post(f"{BASE_URL}/chat/", json=chat_payload, headers={"Authorization": f"Bearer {patient_token}"})
    if r.status_code == 200:
        print_result("Chatbot", True)
    else:
        print_result("Chatbot", False, r.text)

    # 9. Emergency Warning System
    emergency_payload = {
        "text": "I am having a heart attack",
        "language": "en"
    }
    r = requests.post(f"{BASE_URL}/symptoms/analyze", json=emergency_payload, headers={"Authorization": f"Bearer {patient_token}"})
    if r.status_code == 200 and r.json().get("is_emergency") is True:
        print_result("Emergency Warning System", True)
    else:
        print_result("Emergency Warning System", False, r.text)
        
    # 10. Logout
    r = requests.post(f"{BASE_URL}/auth/logout", headers={"Authorization": f"Bearer {patient_token}"})
    if r.status_code == 200:
        print_result("Logout", True)
    else:
        print_result("Logout", False, r.text)

    print("--- Tests Complete ---")

if __name__ == "__main__":
    run_tests()
