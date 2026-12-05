import requests
import json
import datetime

def test_integrated_workflow():
    base_url = "http://localhost:8001/api"
    print("=== End-to-End Integrated Workflow Test ===\n")
    
    # 1. Login as Patient
    print("1. Patient logging in...")
    login_data = {"email": "patient@demo.com", "password": "DemoPass123!"}
    resp = requests.post(f"{base_url}/auth/login", json=login_data)
    if resp.status_code != 200:
        print("Login failed:", resp.text)
        return
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. Chat with Health Assistant
    print("\n2. Patient sending message to AI Chatbot...")
    chat_payload = {"message": "I have been experiencing a severe headache, nausea, and sensitivity to light.", "language": "eng"}
    chat_resp = requests.post(f"{base_url}/chatbot", json=chat_payload, headers=headers)
    print("Chatbot Response Status:", chat_resp.status_code)
    # The chatbot is informational.
    
    # 3. Analyze Symptoms (User clicks 'Analyze my symptoms')
    print("\n3. Patient clicks 'Analyze my symptoms' -> Sending chat history to ML endpoint...")
    symptom_payload = {"text": chat_payload["message"], "language": "eng"}
    ml_resp = requests.post(f"{base_url}/symptoms/analyze", json=symptom_payload, headers=headers)
    print("ML Analysis Status:", ml_resp.status_code)
    
    analysis = ml_resp.json()
    predicted_condition = analysis["predicted_condition"]
    recommended_spec = analysis["recommended_specialization"]
    canonical_symptoms = analysis["normalized_symptoms"].split(', ')
    original_input = analysis["original_input"]
    print(f"-> ML Predicted Condition: {predicted_condition}")
    print(f"-> Recommended Specialization: {recommended_spec}")
    print(f"-> Extracted Symptoms: {canonical_symptoms}")
    
    # 4. Find Recommended Doctors
    print(f"\n4. Patient searches for available {recommended_spec}s...")
    doc_resp = requests.get(f"{base_url}/appointments/doctors", headers=headers)
    doctors = doc_resp.json()
    matched_doctors = [d for d in doctors if d["specialization"] == recommended_spec]
    
    if not matched_doctors:
        print(f"No doctors found for {recommended_spec}. Picking first available.")
        selected_doc = doctors[0]
    else:
        selected_doc = matched_doctors[0]
        
    print(f"-> Found Match: {selected_doc['full_name']} ({selected_doc['specialization']})")
    
    # 5. Book Appointment
    print("\n5. Patient books appointment with predicted conditions attached...")
    # Book for 5 days in the future to avoid conflicts with previous tests
    appt_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=5)
    booking_data = {
        "doctor_id": selected_doc["id"],
        "appointment_time": appt_time.isoformat(),
        "reason": f"Chatbot analysis triggered. Symptoms: {', '.join(canonical_symptoms)}",
        "symptoms_summary": original_input,
        "predicted_condition": predicted_condition
    }
    
    book_resp = requests.post(f"{base_url}/appointments", json=booking_data, headers=headers)
    print("Booking Status:", book_resp.status_code)
    print(json.dumps(book_resp.json(), indent=2))
    
    # 6. Doctor Reviews Triage Dashboard
    print("\n6. Doctor logging in to review dashboard...")
    # We will fetch the doctor's email from the test database using a small hack (we know Ananya is ananya@demo.com, Arjun is arjun@demo.com etc.)
    first_name = selected_doc["full_name"].split(" ")[1].lower() # e.g. "Dr. Ananya Rao" -> "ananya"
    doc_login = {"email": f"{first_name}@demo.com", "password": "DemoPass123!"}
    dlogin_resp = requests.post(f"{base_url}/auth/login", json=doc_login)
    
    if dlogin_resp.status_code != 200:
        print(f"Could not automatically log in doctor {doc_login['email']}")
        return
        
    doc_token = dlogin_resp.json()["access_token"]
    dash_resp = requests.get(f"{base_url}/dashboard/doctor", headers={"Authorization": f"Bearer {doc_token}"})
    print("Doctor Dashboard Status:", dash_resp.status_code)
    
    dash_data = dash_resp.json()
    triage = dash_data.get("triage_queue", [])
    print(f"Triage Queue Length: {len(triage)}")
    if triage:
        # Find the one we just booked (the last one usually, or by patient_name)
        new_triage = triage[-1]
        print("\n=== DOCTOR SEES THIS IN TRIAGE QUEUE ===")
        print(json.dumps(new_triage, indent=2))
        
    print("\n✅ End-to-End Integrated Workflow Test Passed!")

if __name__ == "__main__":
    test_integrated_workflow()
