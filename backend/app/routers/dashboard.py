from typing import List
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.appointment import Appointment
from app.api.deps import get_current_user, require_patient, require_doctor
from app.schemas.dashboard import PatientDashboardResponse, DoctorDashboardResponse, AppointmentResponse, DoctorTriagePatient

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/patient", response_model=PatientDashboardResponse)
def get_patient_dashboard(
    current_user: User = Depends(require_patient),
    db: Session = Depends(get_db)
):
    # Fetch upcoming appointments
    now = datetime.now(timezone.utc)
    appointments = db.query(Appointment).filter(
        Appointment.patient_id == current_user.id,
        Appointment.status.in_(["pending", "scheduled", "emergency"])
    ).order_by(Appointment.appointment_time.asc()).limit(5).all()
    
    app_responses = []
    for app in appointments:
        doctor = db.query(User).filter(User.id == app.doctor_id).first()
        app_resp = AppointmentResponse.model_validate(app)
        app_resp.doctor_name = doctor.full_name if doctor else "Unknown Doctor"
        app_responses.append(app_resp)
        
    return PatientDashboardResponse(
        user=current_user,
        upcoming_appointments=app_responses,
        recent_reports_count=0  # Placeholder for future feature
    )

@router.get("/doctor", response_model=DoctorDashboardResponse)
def get_doctor_dashboard(
    current_user: User = Depends(require_doctor),
    db: Session = Depends(get_db)
):
    # Fetch upcoming appointments
    now = datetime.now(timezone.utc)
    appointments = db.query(Appointment).filter(
        Appointment.doctor_id == current_user.id,
        Appointment.status.in_(["pending", "scheduled", "emergency"])
    ).order_by(Appointment.appointment_time.asc()).limit(5).all()
    
    app_responses = []
    triage_queue = []
    
    for app in appointments:
        patient = db.query(User).filter(User.id == app.patient_id).first()
        app_resp = AppointmentResponse.model_validate(app)
        app_resp.patient_name = patient.full_name if patient else "Unknown Patient"
        app_responses.append(app_resp)
        
        if patient:
            profile = patient.patient_profile
            # Use the actual ML prediction data stored in the appointment
            is_emergency = app.status == "emergency" or (app.predicted_condition and app.predicted_condition.startswith("Emergency"))
            
            triage_queue.append(
                DoctorTriagePatient(
                    id=app.id,  # Use appointment id to uniquely identify this triage item
                    patient_name=patient.full_name,
                    age=str(profile.date_of_birth) if profile and profile.date_of_birth else "N/A",
                    input_language=patient.preferred_language,
                    native_transcript=app.symptoms_summary or "Patient booked via portal.",
                    canonical_symptoms=[app.predicted_condition] if app.predicted_condition else ["Unknown"],
                    triage_level="emergency" if is_emergency else "routine",
                    time_ago=app.appointment_time.isoformat(),
                    height_cm=profile.height_cm if profile else None,
                    weight_kg=profile.weight_kg if profile else None,
                    blood_group=profile.blood_group if profile else None,
                    medical_history_notes=profile.medical_history_notes if profile else None,
                    allergies=profile.allergies if profile else None,
                )
            )

    return DoctorDashboardResponse(
        user=current_user,
        triage_queue=triage_queue,
        upcoming_appointments=app_responses
    )
