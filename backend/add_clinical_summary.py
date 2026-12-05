import os

file_path = "app/routers/appointments.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

new_endpoint = """
from app.models.symptoms import SymptomAnalysisLog
from app.models.user import PatientProfile

@router.get("/{appointment_id}/clinical-summary")
def get_clinical_summary(
    appointment_id: int, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    \"\"\"Doctor Portal: Get comprehensive clinical-style AI summary for an appointment.\"\"\"
    app = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Appointment not found")
        
    # Authorization: Doctor can only see their own appointments. Patient can see their own.
    if current_user.role == "doctor" and app.doctor_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this patient's data")
    if current_user.role == "patient" and app.patient_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this data")

    # Fetch related records
    patient = db.query(User).filter(User.id == app.patient_id).first()
    patient_profile = patient.patient_profile if patient else None
    
    doctor = db.query(User).filter(User.id == app.doctor_id).first()
    doctor_profile = doctor.doctor_profile if doctor else None
    
    symptom_log = db.query(SymptomAnalysisLog).filter(SymptomAnalysisLog.id == app.symptom_analysis_id).first() if app.symptom_analysis_id else None

    # Calculate age if DOB exists (format YYYY-MM-DD assumed)
    age = None
    if patient_profile and patient_profile.date_of_birth:
        try:
            dob_date = datetime.strptime(patient_profile.date_of_birth, "%Y-%m-%d")
            today = datetime.now()
            age = today.year - dob_date.year - ((today.month, today.day) < (dob_date.month, dob_date.day))
        except:
            pass

    return {
        "patient": {
            "name": patient.full_name if patient else "Unknown",
            "age": age,
            "date_of_birth": patient_profile.date_of_birth if patient_profile else None,
            "gender": patient_profile.gender if patient_profile else None,
            "height_cm": patient_profile.height_cm if patient_profile else None,
            "weight_kg": patient_profile.weight_kg if patient_profile else None,
            "previous_health_conditions": patient_profile.medical_history_notes if patient_profile else None,
            "allergies": patient_profile.allergies if patient_profile else [],
            "preferred_language": patient.preferred_language if patient else "eng"
        },
        "symptoms": {
            "original_input": symptom_log.raw_symptoms if symptom_log else app.symptoms_summary,
            "normalized_symptoms": symptom_log.normalized_symptoms if symptom_log else [],
            "language": symptom_log.language_code if symptom_log else None,
            "timestamp": symptom_log.created_at.isoformat() if symptom_log else None
        } if symptom_log or app.symptoms_summary else None,
        "ai_analysis": {
            "predicted_condition": symptom_log.predicted_category if symptom_log else app.predicted_condition,
            "confidence": symptom_log.confidence_score if symptom_log else None,
            "model_version": symptom_log.model_version if symptom_log else None,
            "recommended_specialization": symptom_log.recommended_specialization if symptom_log else None,
            "urgency": symptom_log.urgency if symptom_log else None,
            "urgency_reason": symptom_log.urgency_reason if symptom_log else None
        } if symptom_log or app.predicted_condition else None,
        "appointment": {
            "doctor_name": doctor.full_name if doctor else "Unknown",
            "doctor_specialization": doctor_profile.specialization if doctor_profile else "Unknown",
            "appointment_date": app.appointment_time.strftime("%Y-%m-%d"),
            "appointment_time": app.appointment_time.strftime("%H:%M:%S"),
            "status": app.status,
            "booking_timestamp": app.created_at.isoformat()
        }
    }
"""

content += new_endpoint

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Added get_clinical_summary to appointments router")
