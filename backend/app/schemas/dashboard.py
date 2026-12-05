from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from .auth import UserResponse

class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    patient_id: int
    doctor_id: int
    appointment_time: datetime
    status: str
    reason: Optional[str] = None
    symptoms_summary: Optional[str] = None
    # Add minimal info about the counterpart to display in UI
    doctor_name: Optional[str] = None
    patient_name: Optional[str] = None

class PatientDashboardResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user: UserResponse
    upcoming_appointments: List[AppointmentResponse]
    recent_reports_count: int

class DoctorTriagePatient(BaseModel):
    id: int
    patient_name: str
    age: str
    input_language: str
    native_transcript: str
    canonical_symptoms: List[str]
    triage_level: str
    time_ago: str
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    blood_group: Optional[str] = None
    medical_history_notes: Optional[str] = None
    allergies: Optional[list] = None

class DoctorDashboardResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user: UserResponse
    triage_queue: List[DoctorTriagePatient]
    upcoming_appointments: List[AppointmentResponse]
