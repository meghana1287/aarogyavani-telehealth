from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, ConfigDict
from app.core.database import get_db
from app.models.user import User, PatientProfile, DoctorProfile
from app.models.appointment import Appointment
from app.api.deps import get_current_user, require_admin

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    role: str
    full_name: str
    phone: Optional[str] = None
    preferred_language: str
    is_active: bool


class AdminAppointmentResponse(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    appointment_time: str
    status: str
    reason: Optional[str] = None
    patient_name: Optional[str] = None
    doctor_name: Optional[str] = None


class AdminStatsResponse(BaseModel):
    total_patients: int
    total_doctors: int
    total_appointments: int
    active_users: int


@router.get("/stats", response_model=AdminStatsResponse)
def get_admin_stats(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get platform statistics for admin dashboard."""
    return AdminStatsResponse(
        total_patients=db.query(User).filter(User.role == "patient").count(),
        total_doctors=db.query(User).filter(User.role == "doctor").count(),
        total_appointments=db.query(Appointment).count(),
        active_users=db.query(User).filter(User.is_active == True).count()
    )


@router.get("/patients", response_model=List[AdminUserResponse])
def list_patients(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """List all registered patients."""
    patients = db.query(User).filter(User.role == "patient").order_by(User.created_at.desc()).all()
    return [AdminUserResponse.model_validate(p) for p in patients]


@router.get("/doctors", response_model=List[AdminUserResponse])
def list_doctors(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """List all registered doctors."""
    doctors = db.query(User).filter(User.role == "doctor").order_by(User.created_at.desc()).all()
    return [AdminUserResponse.model_validate(d) for d in doctors]


@router.get("/appointments", response_model=List[AdminAppointmentResponse])
def list_appointments(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """List all appointments for admin oversight."""
    appts = db.query(Appointment).order_by(Appointment.appointment_time.desc()).limit(50).all()
    results = []
    for a in appts:
        patient = db.query(User).filter(User.id == a.patient_id).first()
        doctor = db.query(User).filter(User.id == a.doctor_id).first()
        resp = AdminAppointmentResponse(
            id=a.id,
            patient_id=a.patient_id,
            doctor_id=a.doctor_id,
            appointment_time=a.appointment_time.isoformat(),
            status=a.status,
            reason=a.reason,
            patient_name=patient.full_name if patient else "Unknown",
            doctor_name=doctor.full_name if doctor else "Unknown"
        )
        results.append(resp)
    return results


@router.patch("/users/{user_id}/toggle-active")
def toggle_user_active(
    user_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Toggle a user's active status (activate/deactivate)."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate your own admin account")
    user.is_active = not user.is_active
    db.commit()
    return {"id": user.id, "is_active": user.is_active, "message": f"User {'activated' if user.is_active else 'deactivated'}"}
