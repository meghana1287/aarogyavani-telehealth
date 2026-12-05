from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base, UTCDateTime

class MedicalReport(Base):
    __tablename__ = "medical_reports"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Metadata
    original_filename = Column(String(255), nullable=False)
    storage_filename = Column(String(255), nullable=False, unique=True, index=True)
    mime_type = Column(String(100), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    
    uploaded_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc))

    # Relationships
    patient = relationship("User", foreign_keys=[patient_id])
    shares = relationship("ReportShare", back_populates="report", cascade="all, delete-orphan")

class ReportShare(Base):
    __tablename__ = "report_shares"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    report_id = Column(Integer, ForeignKey("medical_reports.id", ondelete="CASCADE"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    shared_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc))

    # Relationships
    report = relationship("MedicalReport", back_populates="shares")
    doctor = relationship("User", foreign_keys=[doctor_id])
