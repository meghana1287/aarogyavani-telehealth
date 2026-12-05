from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field, field_validator

class AppointmentCreate(BaseModel):
    doctor_id: int
    appointment_time: datetime
    reason: Optional[str] = None
    symptoms_summary: Optional[str] = None
    predicted_condition: Optional[str] = None
    symptom_analysis_id: Optional[int] = None
    
    @field_validator("appointment_time")
    @classmethod
    def validate_future_time(cls, v: datetime):
        if v.tzinfo is None:
            # Assume UTC if naive, but recommend timezone-aware
            pass
        # Basic validation handled by API logic
        return v

class AppointmentUpdateStatus(BaseModel):
    status: str = Field(..., pattern="^(pending|scheduled|completed|cancelled|rejected)$")

class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    patient_id: int
    doctor_id: int
    appointment_time: datetime
    status: str
    reason: Optional[str] = None
    symptoms_summary: Optional[str] = None
    predicted_condition: Optional[str] = None
    symptom_analysis_id: Optional[int] = None
    created_at: datetime
    
    # Extra fields for display
    doctor_name: Optional[str] = None
    patient_name: Optional[str] = None
    doctor_specialization: Optional[str] = None

class DoctorPublicProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    specialization: str
    experience_years: int
    languages_spoken: List[str]
    consultation_fee: float
    bio: Optional[str] = None
    hospital_clinic: Optional[str] = None
    city: Optional[str] = None
    consultation_type: str = "online"
    available_days: List[str] = []
    available_time_slots: List[str] = []
    rating: float = 4.5

class ConsultationMessageCreate(BaseModel):
    message_text: str

class ConsultationMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    appointment_id: int
    sender_id: int
    sender_name: str
    sender_role: str
    message_text: str
    created_at: datetime

