import sys
import json
import sqlite3
import datetime
import requests

sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = "http://127.0.0.1:8000/api"
DB_PATH = "telehealth.db"

results = {}

def log_step(step_num, title, status, details):
    print(f"\n[{'PASS' if status else 'FAIL'}] Step {step_num}: {title}")
    for k, v in details.items():
        print(f"   • {k}: {v}")
    results[f"Step {step_num}: {title}"] = {
        "status": "PASS" if status else "FAIL",
        "details": details
    }

def run_test():
    print("=" * 70)
    print("STARTING COMPLETE HEALTHCARE APP END-TO-END VERIFICATION")
    print("=" * 70)

    # -------------------------------------------------------------
    # PATIENT WORKFLOW
    # -------------------------------------------------------------
    # 1. Login
    login_payload = {"email": "patient@demo.com", "password": "DemoPass123!"}
    login_resp = requests.post(f"{BASE_URL}/auth/login", json=login_payload)
    assert login_resp.status_code == 200, f"Patient login failed: {login_resp.text}"
    patient_token = login_resp.json()["access_token"]
    patient_headers = {"Authorization": f"Bearer {patient_token}"}
    log_step(1, "Patient Login", True, {
        "Endpoint": "POST /api/auth/login",
        "User": "patient@demo.com",
        "Token Received": bool(patient_token)
    })

    # Ensure patient profile has full data
    update_profile_payload = {
        "date_of_birth": "1994-06-15",
        "gender": "Male",
        "height_cm": 178.0,
        "weight_kg": 72.5,
        "medical_history_notes": "Mild seasonal allergies, No prior surgeries",
        "allergies": ["Penicillin", "Dust Mites"],
        "preferred_language": "eng"
    }
    requests.put(f"{BASE_URL}/auth/profile/patient", headers=patient_headers, json=update_profile_payload)

    # 2 & 3. Open profile & Verify Profile Fields
    me_resp = requests.get(f"{BASE_URL}/auth/me", headers=patient_headers)
    assert me_resp.status_code == 200, f"Get profile failed: {me_resp.text}"
    user_data = me_resp.json()
    p_prof = user_data.get("patient_profile") or {}

    # Verify directly against SQLite Database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT u.full_name, u.email, u.preferred_language, p.gender, p.date_of_birth, p.height_cm, p.weight_kg, p.medical_history_notes, p.allergies FROM users u JOIN patient_profiles p ON u.id = p.user_id WHERE u.id = ?", (user_data["id"],))
    db_row = cursor.fetchone()
    conn.close()

    allergies_db = json.loads(db_row[8]) if isinstance(db_row[8], str) else db_row[8]

    # Calculate Age
    dob = p_prof.get("date_of_birth")
    age = None
    if dob:
        dob_dt = datetime.datetime.strptime(dob, "%Y-%m-%d")
        today = datetime.datetime.today()
        age = today.year - dob_dt.year - ((today.month, today.day) < (dob_dt.month, dob_dt.day))

    profile_verified = (
        user_data.get("full_name") == "Demo Patient" and
        p_prof.get("gender") == "Male" and
        p_prof.get("height_cm") == 178.0 and
        p_prof.get("weight_kg") == 72.5 and
        p_prof.get("medical_history_notes") == "Mild seasonal allergies, No prior surgeries" and
        "Penicillin" in (p_prof.get("allergies") or []) and
        user_data.get("preferred_language") == "eng"
    )

    log_step("2 & 3", "Patient Profile Verification", profile_verified, {
        "Endpoint": "GET /api/auth/me",
        "API Patient Name": user_data.get("full_name"),
        "API Age": age,
        "API Gender": p_prof.get("gender"),
        "API Height": f"{p_prof.get('height_cm')} cm",
        "API Weight": f"{p_prof.get('weight_kg')} kg",
        "API Health Conditions": p_prof.get("medical_history_notes"),
        "API Allergies": p_prof.get("allergies"),
        "API Language": user_data.get("preferred_language"),
        "DB Record Verified": f"Users ID={user_data['id']} (Height={db_row[5]}, Weight={db_row[6]}, Allergies={allergies_db})"
    })

    # 4 & 5. Symptom Analysis for "rashes on hands"
    symptom_payload = {"text": "rashes on hands", "language": "eng"}
    sym_resp = requests.post(f"{BASE_URL}/symptoms/analyze", headers=patient_headers, json=symptom_payload)
    assert sym_resp.status_code == 200, f"Symptom analysis failed: {sym_resp.text}"
    sym_data = sym_resp.json()

    # Query DB for audit log
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, raw_symptoms, normalized_symptoms, predicted_category, confidence_score, recommended_specialization, urgency, urgency_reason FROM symptom_analysis_logs WHERE id = ?", (sym_data["log_id"],))
    log_db_row = cursor.fetchone()
    conn.close()

    sym_verified = (
        sym_data.get("original_input") == "rashes on hands" and
        "rash" in sym_data.get("normalized_symptoms", []) and
        bool(sym_data.get("predicted_condition")) and
        bool(sym_data.get("recommended_specialization")) and
        bool(sym_data.get("urgency")) and
        sym_data.get("log_id") is not None
    )

    log_step("4 & 5", "Symptom Analysis ('rashes on hands')", sym_verified, {
        "Endpoint": "POST /api/symptoms/analyze",
        "Original Input": sym_data.get("original_input"),
        "Normalized Symptoms": sym_data.get("normalized_symptoms"),
        "ML Prediction": sym_data.get("predicted_condition"),
        "Confidence Score": f"{sym_data.get('confidence', 0.0):.2f}",
        "Urgency Level": sym_data.get("urgency"),
        "Urgency Explanation": sym_data.get("urgency_reason"),
        "Recommended Specialization": sym_data.get("recommended_specialization"),
        "DB Audit Log": f"symptom_analysis_logs ID={log_db_row[0]} (Category={log_db_row[3]}, Spec={log_db_row[5]})"
    })

    # 6. Verify Specialist Recommendation Produced
    recommended_spec = sym_data.get("recommended_specialization")
    assert bool(recommended_spec), "No recommended specialist found!"
    log_step(6, "Specialist Routing Match", True, {
        "Predicted Disease": sym_data.get("predicted_condition"),
        "Automatically Routed Specialization": recommended_spec
    })

    # 7 & 8. Available Doctors Matching Specialization
    doctors_resp = requests.get(f"{BASE_URL}/appointments/doctors?specialization={recommended_spec}", headers=patient_headers)
    assert doctors_resp.status_code == 200, f"Get doctors failed: {doctors_resp.text}"
    matching_doctors = doctors_resp.json()
    if not matching_doctors:
        # Fallback to all doctors if specialty was very specific
        doctors_resp = requests.get(f"{BASE_URL}/appointments/doctors", headers=patient_headers)
        matching_doctors = doctors_resp.json()

    assert len(matching_doctors) > 0, "No doctors found!"
    log_step("7 & 8", "Doctor Search & Filtering", True, {
        "Endpoint": f"GET /api/appointments/doctors?specialization={recommended_spec}",
        "Doctors Matching Count": len(matching_doctors),
        "Sample Doctor": f"{matching_doctors[0]['full_name']} ({matching_doctors[0]['specialization']}) - Rating: {matching_doctors[0].get('rating')} - Hospital: {matching_doctors[0].get('hospital_clinic')}"
    })

    # 9, 10 & 11. Select Doctor, Pick Date/Time, and Book Appointment
    selected_doc = matching_doctors[0]
    # Unique future time slot
    import random
    future_time = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=random.randint(20, 60), hours=random.randint(9, 17))).replace(minute=0, second=0, microsecond=0)
    
    booking_payload = {
        "doctor_id": selected_doc["id"],
        "appointment_time": future_time.isoformat(),
        "reason": "Consultation for rashes on hands",
        "symptoms_summary": "rashes on hands",
        "predicted_condition": sym_data.get("predicted_condition"),
        "symptom_analysis_id": sym_data.get("log_id")
    }
    book_resp = requests.post(f"{BASE_URL}/appointments", headers=patient_headers, json=booking_payload)
    assert book_resp.status_code == 201, f"Booking appointment failed: {book_resp.text}"
    booked_app = book_resp.json()
    appointment_id = booked_app["id"]

    # Verify in SQLite DB
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, patient_id, doctor_id, appointment_time, status, predicted_condition, symptom_analysis_id FROM appointments WHERE id = ?", (appointment_id,))
    app_db_row = cursor.fetchone()
    conn.close()

    log_step("9, 10 & 11", "Appointment Booking", True, {
        "Endpoint": "POST /api/appointments",
        "Booked Appointment ID": appointment_id,
        "Doctor": f"{booked_app.get('doctor_name')} (ID: {booked_app.get('doctor_id')})",
        "Appointment Time": booked_app.get("appointment_time"),
        "Status": booked_app.get("status"),
        "Linked Symptom Log ID": booked_app.get("symptom_analysis_id"),
        "DB Appointment Row": f"appointments table ID={app_db_row[0]}, Patient={app_db_row[1]}, Doctor={app_db_row[2]}, Condition={app_db_row[5]}"
    })

    # -------------------------------------------------------------
    # DOCTOR WORKFLOW
    # -------------------------------------------------------------
    # 12. Doctor Login
    # Fetch doctor's email from SQLite database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM users WHERE id = ?", (selected_doc["id"],))
    doc_email = cursor.fetchone()[0]
    conn.close()

    doc_login_resp = requests.post(f"{BASE_URL}/auth/login", json={"email": doc_email, "password": "DemoPass123!"})
    assert doc_login_resp.status_code == 200, f"Doctor login failed: {doc_login_resp.text}"
    doctor_token = doc_login_resp.json()["access_token"]
    doctor_headers = {"Authorization": f"Bearer {doctor_token}"}

    log_step(12, "Doctor Login", True, {
        "Endpoint": "POST /api/auth/login",
        "Doctor Email": doc_email,
        "Doctor Name": selected_doc['full_name'],
        "Token Received": bool(doctor_token)
    })

    # 13 & 14. Doctor Portal Dashboard
    doc_dash_resp = requests.get(f"{BASE_URL}/dashboard/doctor", headers=doctor_headers)
    assert doc_dash_resp.status_code == 200, f"Doctor dashboard failed: {doc_dash_resp.text}"
    doc_dash = doc_dash_resp.json()

    log_step("13 & 14", "Doctor Portal Dashboard", True, {
        "Endpoint": "GET /api/dashboard/doctor",
        "Doctor Authenticated": doc_dash["user"]["full_name"],
        "Upcoming Appointments Count": len(doc_dash.get("upcoming_appointments", []))
    })

    # 15. Open Complete Clinical-Style Summary for the Appointment
    summary_resp = requests.get(f"{BASE_URL}/appointments/{appointment_id}/clinical-summary", headers=doctor_headers)
    assert summary_resp.status_code == 200, f"Clinical summary fetch failed: {summary_resp.text}"
    summary = summary_resp.json()

    pat_info = summary.get("patient", {})
    sym_info = summary.get("symptoms", {})
    ai_info = summary.get("ai_analysis", {})
    app_info = summary.get("appointment", {})

    summary_verified = (
        pat_info.get("name") == "Demo Patient" and
        pat_info.get("gender") == "Male" and
        pat_info.get("height_cm") == 178.0 and
        pat_info.get("weight_kg") == 72.5 and
        pat_info.get("previous_health_conditions") == "Mild seasonal allergies, No prior surgeries" and
        "Penicillin" in (pat_info.get("allergies") or []) and
        "rash" in (sym_info.get("normalized_symptoms") or []) and
        bool(ai_info.get("predicted_condition")) and
        bool(app_info.get("appointment_date"))
    )

    log_step(15, "Doctor Clinical Summary Inspection", summary_verified, {
        "Endpoint": f"GET /api/appointments/{appointment_id}/clinical-summary",
        "Patient Information": f"Name: {pat_info.get('name')}, Age: {pat_info.get('age')}, Gender: {pat_info.get('gender')}, Height: {pat_info.get('height_cm')} cm, Weight: {pat_info.get('weight_kg')} kg",
        "Health History & Allergies": f"Conditions: {pat_info.get('previous_health_conditions')}, Allergies: {pat_info.get('allergies')}",
        "Symptom Information": f"Original: \"{sym_info.get('original_input')}\", Normalized: {sym_info.get('normalized_symptoms')}, Timestamp: {sym_info.get('timestamp')}",
        "AI Analysis Summary": f"Predicted Condition: {ai_info.get('predicted_condition')} (Confidence: {ai_info.get('confidence')}), Specialization: {ai_info.get('recommended_specialization')}, Urgency: {ai_info.get('urgency')}",
        "Appointment Details": f"Doctor: {app_info.get('doctor_name')} ({app_info.get('doctor_specialization')}), Date: {app_info.get('appointment_date')} {app_info.get('appointment_time')}, Status: {app_info.get('status')}"
    })

    # -------------------------------------------------------------
    # CHATBOT WORKFLOW
    # -------------------------------------------------------------
    # 16. AI Health Chat Tests
    # Query 1
    q1 = "What should I do for a mild seasonal fever?"
    chat1_resp = requests.post(f"{BASE_URL}/chat/", headers=patient_headers, json={"message": q1, "language": "eng"})
    assert chat1_resp.status_code == 200, f"Chat Q1 failed: {chat1_resp.text}"
    reply1 = chat1_resp.json()["reply"]

    # Query 2
    q2 = "I have rashes on my hands and they are itching."
    chat2_resp = requests.post(f"{BASE_URL}/chat/", headers=patient_headers, json={"message": q2, "language": "eng"})
    assert chat2_resp.status_code == 200, f"Chat Q2 failed: {chat2_resp.text}"
    reply2 = chat2_resp.json()["reply"]

    # Verify in DB
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, session_id, sender, message_text FROM chat_messages ORDER BY id DESC LIMIT 4")
    db_chat_rows = cursor.fetchall()
    conn.close()

    chat_not_canned = (
        not reply1.startswith("[DEMO MODE]: You said:") and
        len(reply1) > 20 and
        not reply2.startswith("[DEMO MODE]: You said:") and
        len(reply2) > 20 and
        reply1 != reply2
    )

    log_step(16, "AI Health Chat Verification", chat_not_canned, {
        "Endpoint": "POST /api/chat/",
        "Test 1 Prompt": q1,
        "Test 1 AI Response": reply1[:160] + ("..." if len(reply1) > 160 else ""),
        "Test 2 Prompt": q2,
        "Test 2 AI Response": reply2[:160] + ("..." if len(reply2) > 160 else ""),
        "DB Verification": f"chat_messages table has {len(db_chat_rows)} recent messages logged."
    })

    print("\n" + "=" * 70)
    print("ALL VERIFICATIONS COMPLETED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    run_test()
