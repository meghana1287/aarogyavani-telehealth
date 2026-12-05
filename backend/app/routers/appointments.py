from typing import List
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User, DoctorProfile
from app.models.appointment import Appointment, ConsultationMessage
from app.api.deps import get_current_user, require_patient, require_doctor
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdateStatus,
    AppointmentResponse,
    DoctorPublicProfile,
    ConsultationMessageCreate,
    ConsultationMessageResponse,
)

router = APIRouter(prefix="/appointments", tags=["Appointments"])

from typing import Optional

@router.get("/doctors", response_model=List[DoctorPublicProfile])
def get_available_doctors(specialization: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Patient feature: View available doctors."""
    # current_user can be patient or doctor, but mostly patient uses this
    query = db.query(User).join(DoctorProfile).filter(
        User.role == "doctor",
        User.is_active == True,
        DoctorProfile.is_available == True
    )
    if specialization:
        query = query.filter(DoctorProfile.specialization.ilike(f"%{specialization}%"))
    doctors = query.all()
    
    result = []
    for doc in doctors:
        dp = doc.doctor_profile
        result.append(DoctorPublicProfile(
            id=doc.id,
            full_name=doc.full_name,
            specialization=dp.specialization,
            experience_years=dp.experience_years,
            languages_spoken=dp.languages_spoken,
            consultation_fee=dp.consultation_fee,
            bio=dp.bio,
            hospital_clinic=dp.hospital_clinic,
            city=dp.city,
            consultation_type=dp.consultation_type,
            available_days=dp.available_days,
            available_time_slots=dp.available_time_slots,
            rating=dp.rating
        ))
    return result

@router.post("", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def book_appointment(
    payload: AppointmentCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_patient)
):
    """Patient feature: Book a new appointment."""
    # Ensure doctor exists
    doctor = db.query(User).filter(User.id == payload.doctor_id, User.role == "doctor").first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
        
    # Time validation: Must be in the future
    # Handle timezone naive vs aware
    app_time = payload.appointment_time
    if app_time.tzinfo is None:
        app_time = app_time.replace(tzinfo=timezone.utc)
        
    if app_time < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Appointment time must be in the future")
        
    # Prevent conflicting appointments (double booking for doctor)
    # Simple check: no appointments within 30 minutes of each other
    start_window = app_time - timedelta(minutes=29)
    end_window = app_time + timedelta(minutes=29)
    
    conflict = db.query(Appointment).filter(
        Appointment.doctor_id == doctor.id,
        Appointment.status.in_(["pending", "scheduled"]),
        Appointment.appointment_time.between(start_window, end_window)
    ).first()
    
    if conflict:
        raise HTTPException(status_code=409, detail="Doctor is not available at the selected time")
        
    # Also check if patient is double booking themselves
    patient_conflict = db.query(Appointment).filter(
        Appointment.patient_id == current_user.id,
        Appointment.status.in_(["pending", "scheduled"]),
        Appointment.appointment_time.between(start_window, end_window)
    ).first()
    
    if patient_conflict:
        raise HTTPException(status_code=409, detail="You already have an appointment around this time")

    new_app = Appointment(
        patient_id=current_user.id,
        doctor_id=doctor.id,
        appointment_time=app_time,
        status="pending",
        reason=payload.reason,
        symptoms_summary=payload.symptoms_summary,
        predicted_condition=payload.predicted_condition,
        symptom_analysis_id=payload.symptom_analysis_id
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    
    resp = AppointmentResponse.model_validate(new_app)
    resp.doctor_name = doctor.full_name
    resp.patient_name = current_user.full_name
    resp.doctor_specialization = doctor.doctor_profile.specialization
    return resp

@router.get("", response_model=List[AppointmentResponse])
def get_appointments(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """View appointment history and upcoming (both patient and doctor)."""
    if current_user.role == "patient":
        appointments = db.query(Appointment).filter(Appointment.patient_id == current_user.id).order_by(Appointment.appointment_time.desc()).all()
    elif current_user.role == "doctor":
        appointments = db.query(Appointment).filter(Appointment.doctor_id == current_user.id).order_by(Appointment.appointment_time.desc()).all()
    else:
        appointments = []
        
    results = []
    for app in appointments:
        resp = AppointmentResponse.model_validate(app)
        doc = db.query(User).filter(User.id == app.doctor_id).first()
        pat = db.query(User).filter(User.id == app.patient_id).first()
        resp.doctor_name = doc.full_name if doc else "Unknown"
        resp.patient_name = pat.full_name if pat else "Unknown"
        if doc and doc.doctor_profile:
            resp.doctor_specialization = doc.doctor_profile.specialization
        results.append(resp)
    return results

@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
def update_appointment_status(
    appointment_id: int, 
    payload: AppointmentUpdateStatus,
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """Update appointment status (cancel, accept, reject, complete)."""
    app = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Appointment not found")
        
    # Role-based validation
    if current_user.role == "patient":
        if app.patient_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
        if payload.status != "cancelled":
            raise HTTPException(status_code=403, detail="Patients can only cancel appointments")
            
    elif current_user.role == "doctor":
        if app.doctor_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
        if payload.status not in ["scheduled", "completed", "cancelled", "rejected"]:
            raise HTTPException(status_code=400, detail="Invalid status transition")
            
    app.status = payload.status
    db.commit()
    db.refresh(app)
    
    resp = AppointmentResponse.model_validate(app)
    doc = db.query(User).filter(User.id == app.doctor_id).first()
    pat = db.query(User).filter(User.id == app.patient_id).first()
    resp.doctor_name = doc.full_name if doc else "Unknown"
    resp.patient_name = pat.full_name if pat else "Unknown"
    if doc and doc.doctor_profile:
        resp.doctor_specialization = doc.doctor_profile.specialization
    return resp

from app.models.symptoms import SymptomAnalysisLog
from app.models.user import PatientProfile

@router.get("/{appointment_id}/clinical-summary")
def get_clinical_summary(
    appointment_id: int, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """Doctor Portal: Get comprehensive clinical-style AI summary for an appointment."""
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


@router.get("/{appointment_id}/consultation")
def get_consultation_details(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve video consultation room info for the doctor and patient."""
    app = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if current_user.role != "admin" and current_user.id not in (app.patient_id, app.doctor_id):
        raise HTTPException(status_code=403, detail="Not authorized to join this consultation")

    doctor = db.query(User).filter(User.id == app.doctor_id).first()
    doctor_profile = doctor.doctor_profile if doctor else None
    patient = db.query(User).filter(User.id == app.patient_id).first()
    patient_profile = patient.patient_profile if patient else None

    return {
        "appointment_id": app.id,
        "status": app.status,
        "appointment_time": app.appointment_time.isoformat(),
        "reason": app.reason,
        "symptoms_summary": app.symptoms_summary,
        "predicted_condition": app.predicted_condition,
        "doctor": {
            "id": doctor.id if doctor else app.doctor_id,
            "name": doctor.full_name if doctor else "Doctor",
            "specialization": doctor_profile.specialization if doctor_profile else "General Physician",
        },
        "patient": {
            "id": patient.id if patient else app.patient_id,
            "name": patient.full_name if patient else "Patient",
            "gender": patient_profile.gender if patient_profile else None,
            "blood_group": patient_profile.blood_group if patient_profile else None,
        },
        "current_user": {
            "id": current_user.id,
            "name": current_user.full_name,
            "role": current_user.role,
        }
    }


@router.get("/{appointment_id}/messages", response_model=List[ConsultationMessageResponse])
def get_consultation_messages(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all live messages in a consultation room."""
    app = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if current_user.role != "admin" and current_user.id not in (app.patient_id, app.doctor_id):
        raise HTTPException(status_code=403, detail="Not authorized to view messages")

    messages = (
        db.query(ConsultationMessage)
        .filter(ConsultationMessage.appointment_id == appointment_id)
        .order_by(ConsultationMessage.created_at.asc())
        .all()
    )
    return messages


@router.post("/{appointment_id}/messages", response_model=ConsultationMessageResponse)
def send_consultation_message(
    appointment_id: int,
    payload: ConsultationMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Send a message during the consultation session."""
    text = payload.message_text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    app = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if current_user.role != "admin" and current_user.id not in (app.patient_id, app.doctor_id):
        raise HTTPException(status_code=403, detail="Not authorized to send messages in this consultation")

    sender_role = current_user.role if current_user.role in ("doctor", "patient") else "participant"

    msg = ConsultationMessage(
        appointment_id=app.id,
        sender_id=current_user.id,
        sender_name=current_user.full_name,
        sender_role=sender_role,
        message_text=text,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg

