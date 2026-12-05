from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, Float, ForeignKey, JSON, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.core.database import Base, UTCDateTime

class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('patient', 'doctor', 'admin')", name="ck_users_role"),
        CheckConstraint("preferred_language IN ('eng', 'tel', 'hin', 'mar', 'kan')", name="ck_users_preferred_language"),
    )

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(32), nullable=False, default="patient", index=True)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(32), nullable=True)
    preferred_language = Column(String(16), nullable=False, default="eng")
    is_active = Column(Boolean, nullable=False, default=True)
    hospital_clinic = Column(String(255), nullable=True)
    city = Column(String(128), nullable=True)
    consultation_type = Column(String(64), nullable=False, default="online") # 'online', 'in-person', 'both'
    available_days = Column(JSON, nullable=False, default=lambda: ["Mon", "Tue", "Wed", "Thu", "Fri"])
    available_time_slots = Column(JSON, nullable=False, default=lambda: ["10:00 AM", "11:00 AM", "02:00 PM"])
    rating = Column(Float, nullable=False, default=4.5)
    created_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    patient_profile = relationship("PatientProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    doctor_profile = relationship("DoctorProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")

class PatientProfile(Base):
    __tablename__ = "patient_profiles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    date_of_birth = Column(String(32), nullable=True)
    gender = Column(String(32), nullable=True)
    height_cm = Column(Float, nullable=True)  # Height in centimeters
    weight_kg = Column(Float, nullable=True)  # Weight in kilograms
    blood_group = Column(String(16), nullable=True)
    emergency_contact_name = Column(String(255), nullable=True)
    emergency_contact_phone = Column(String(32), nullable=True)
    medical_history_notes = Column(Text, nullable=True)
    allergies = Column(JSON, nullable=True, default=list)
    hospital_clinic = Column(String(255), nullable=True)
    city = Column(String(128), nullable=True)
    consultation_type = Column(String(64), nullable=False, default="online") # 'online', 'in-person', 'both'
    available_days = Column(JSON, nullable=False, default=lambda: ["Mon", "Tue", "Wed", "Thu", "Fri"])
    available_time_slots = Column(JSON, nullable=False, default=lambda: ["10:00 AM", "11:00 AM", "02:00 PM"])
    rating = Column(Float, nullable=False, default=4.5)
    created_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="patient_profile")

class DoctorProfile(Base):
    __tablename__ = "doctor_profiles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    specialization = Column(String(255), nullable=False, index=True)
    license_number = Column(String(128), unique=True, nullable=False, index=True)
    experience_years = Column(Integer, nullable=False, default=1)
    languages_spoken = Column(JSON, nullable=False, default=list) # e.g. ["eng", "tel", "hin"]
    consultation_fee = Column(Float, nullable=False, default=0.0)
    is_available = Column(Boolean, nullable=False, default=True, index=True)
    bio = Column(Text, nullable=True)
    hospital_clinic = Column(String(255), nullable=True)
    city = Column(String(128), nullable=True)
    consultation_type = Column(String(64), nullable=False, default="online") # 'online', 'in-person', 'both'
    available_days = Column(JSON, nullable=False, default=lambda: ["Mon", "Tue", "Wed", "Thu", "Fri"])
    available_time_slots = Column(JSON, nullable=False, default=lambda: ["10:00 AM", "11:00 AM", "02:00 PM"])
    rating = Column(Float, nullable=False, default=4.5)
    created_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="doctor_profile")

class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    jti = Column(String(64), unique=True, nullable=False, index=True)
    revoked_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc))
