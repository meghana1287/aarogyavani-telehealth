from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base, UTCDateTime

class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    appointment_time = Column(UTCDateTime(), nullable=False)
    status = Column(String(32), nullable=False, default="pending") # pending, scheduled, completed, cancelled, rejected
    reason = Column(Text, nullable=True)
    symptoms_summary = Column(Text, nullable=True)
    predicted_condition = Column(String(255), nullable=True)
    symptom_analysis_id = Column(Integer, ForeignKey("symptom_analysis_logs.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    patient = relationship("User", foreign_keys=[patient_id])
    doctor = relationship("User", foreign_keys=[doctor_id])


class ConsultationMessage(Base):
    __tablename__ = "consultation_messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_name = Column(String(100), nullable=False)
    sender_role = Column(String(20), nullable=False)  # 'patient' or 'doctor'
    message_text = Column(Text, nullable=False)
    created_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc))

    # Relationships
    appointment = relationship("Appointment", foreign_keys=[appointment_id])
    sender = relationship("User", foreign_keys=[sender_id])

