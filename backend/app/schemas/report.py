from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

class ReportShareResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    doctor_id: int
    doctor_name: str
    shared_at: datetime

class MedicalReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    patient_id: int
    original_filename: str
    mime_type: str
    file_size_bytes: int
    uploaded_at: datetime
    
    # Extra fields for display
    patient_name: Optional[str] = None
    shares: Optional[List[ReportShareResponse]] = None

class ShareRequest(BaseModel):
    doctor_id: int
