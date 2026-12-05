from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON
from datetime import datetime, timezone
from app.core.database import Base, UTCDateTime

class SymptomAnalysisLog(Base):
    __tablename__ = "symptom_analysis_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Inputs
    raw_symptoms = Column(String(1000), nullable=False)
    language_code = Column(String(10), nullable=False)
    
    # Outputs
    normalized_symptoms = Column(JSON, nullable=True)
    predicted_category = Column(String(100), nullable=False)
    confidence_score = Column(Float, nullable=False)
    recommended_specialization = Column(String(100), nullable=True)
    urgency = Column(String(50), nullable=True)
    urgency_reason = Column(String(500), nullable=True)
    is_emergency = Column(Boolean, default=False)
    needs_clarification = Column(Boolean, default=False)
    
    # Metadata
    model_version = Column(String(50), default="v1.0")
    created_at = Column(UTCDateTime(), default=lambda: datetime.now(timezone.utc))
