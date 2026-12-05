from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict


class PatientRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    full_name: str = Field(..., min_length=2, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    preferred_language: str = Field("eng", pattern="^(eng|tel|hin|mar|kan)$")
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    blood_group: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    height_cm: Optional[float] = Field(None, gt=0, le=300)
    weight_kg: Optional[float] = Field(None, gt=0, le=500)
    medical_history_notes: Optional[str] = None
    allergies: Optional[List[str]] = None


class DoctorRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    full_name: str = Field(..., min_length=2, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    preferred_language: str = Field("eng", pattern="^(eng|tel|hin|mar|kan)$")
    license_number: str = Field(..., min_length=3, max_length=50)
    specialization: str = Field(..., min_length=2, max_length=100)
    # Accept both field name variants for flexibility
    experience_years: Optional[int] = Field(None, ge=0)
    years_of_experience: Optional[int] = Field(None, ge=0)
    qualification: Optional[str] = Field(None, max_length=100)
    languages_spoken: List[str] = Field(default=["eng"])
    consultation_fee: float = Field(0.0, ge=0.0)
    bio: Optional[str] = None

    @field_validator("languages_spoken")
    @classmethod
    def validate_languages(cls, v):
        valid = {"eng", "tel", "hin", "mar", "kan"}
        for lang in v:
            if lang not in valid:
                raise ValueError(f"Language '{lang}' is not supported. Use eng, tel, hin, mar, or kan.")
        return v

    def get_experience_years(self) -> int:
        """Return whichever experience field is provided, defaulting to 0."""
        if self.experience_years is not None:
            return self.experience_years
        if self.years_of_experience is not None:
            return self.years_of_experience
        return 0


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenRefreshRequest(BaseModel):
    refresh_token: str


class PatientProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    blood_group: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    medical_history_notes: Optional[str] = None
    allergies: Optional[list] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None


class DoctorProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    license_number: str
    specialization: str
    experience_years: int
    languages_spoken: List[str]
    is_available: bool


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str
    full_name: str
    phone: Optional[str] = None
    preferred_language: str
    is_active: bool
    created_at: Optional[datetime] = None
    patient_profile: Optional[PatientProfileResponse] = None
    doctor_profile: Optional[DoctorProfileResponse] = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str = ""          # Convenience: echoes user.role so frontend can check without decoding JWT
    user_id: int = 0        # Convenience: echoes user.id
    user: UserResponse

    @classmethod
    def from_user(cls, user, access_token: str, refresh_token: str) -> "TokenResponse":
        return cls(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            role=user.role,
            user_id=user.id,
            user=UserResponse.model_validate(user),
        )


class MessageResponse(BaseModel):
    message: str
    localized_message: Optional[str] = None
