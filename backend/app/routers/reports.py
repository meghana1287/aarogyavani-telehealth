import os
import uuid
import shutil
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.models.report import MedicalReport, ReportShare
from app.api.deps import get_current_user, require_patient, require_doctor
from app.schemas.report import MedicalReportResponse, ReportShareResponse, ShareRequest

router = APIRouter(prefix="/reports", tags=["Medical Reports"])

STORAGE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "storage", "reports"))
os.makedirs(STORAGE_DIR, exist_ok=True)

ALLOWED_MIME_TYPES = ["application/pdf", "image/jpeg", "image/png"]
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

def get_patient_name(db, patient_id):
    patient = db.query(User).filter(User.id == patient_id).first()
    return patient.full_name if patient else "Unknown"

def get_doctor_name(db, doctor_id):
    doctor = db.query(User).filter(User.id == doctor_id).first()
    return doctor.full_name if doctor else "Unknown"

@router.post("", response_model=MedicalReportResponse, status_code=status.HTTP_201_CREATED)
async def upload_report(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_patient)
):
    """Patient feature: Upload a medical report."""
    
    # 1. Validate MIME type
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF, JPEG, and PNG are allowed.")
    
    # 2. Validate File Size (Read into memory, or check via spool)
    # Since we are using standard UploadFile, we read chunk by chunk or whole
    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File size exceeds the 5MB limit.")
        
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="File is empty.")

    # 3. Secure Filename Generation
    # Do NOT trust the user's filename for the actual storage path
    original_name = file.filename if file.filename else "unnamed_file"
    # Basic sanitization for original filename (display only)
    original_name = os.path.basename(original_name)
    
    ext = ".pdf" if file.content_type == "application/pdf" else (".jpg" if file.content_type == "image/jpeg" else ".png")
    storage_name = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(STORAGE_DIR, storage_name)

    # 4. Save to Disk
    with open(file_path, "wb") as f:
        f.write(file_bytes)

    # 5. Store Metadata in Database
    new_report = MedicalReport(
        patient_id=current_user.id,
        original_filename=original_name,
        storage_filename=storage_name,
        mime_type=file.content_type,
        file_size_bytes=len(file_bytes)
    )
    db.add(new_report)
    db.commit()
    db.refresh(new_report)

    resp = MedicalReportResponse.model_validate(new_report)
    resp.patient_name = current_user.full_name
    resp.shares = []
    return resp

@router.get("", response_model=List[MedicalReportResponse])
def list_reports(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """View uploaded/shared reports metadata."""
    if current_user.role == "patient":
        reports = db.query(MedicalReport).filter(MedicalReport.patient_id == current_user.id).order_by(MedicalReport.uploaded_at.desc()).all()
    elif current_user.role == "doctor":
        # Doctors see reports explicitly shared with them
        shared_report_ids = [rs.report_id for rs in db.query(ReportShare).filter(ReportShare.doctor_id == current_user.id).all()]
        reports = db.query(MedicalReport).filter(MedicalReport.id.in_(shared_report_ids)).order_by(MedicalReport.uploaded_at.desc()).all()
    else:
        reports = []

    results = []
    for r in reports:
        resp = MedicalReportResponse.model_validate(r)
        resp.patient_name = get_patient_name(db, r.patient_id)
        
        # Populate shares only if patient is viewing their own report
        if current_user.role == "patient":
            share_list = []
            for share in r.shares:
                share_list.append(ReportShareResponse(
                    doctor_id=share.doctor_id,
                    doctor_name=get_doctor_name(db, share.doctor_id),
                    shared_at=share.shared_at
                ))
            resp.shares = share_list
        results.append(resp)
        
    return results

@router.get("/{report_id}/download")
def download_report(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Securely serve the file content if authorized."""
    report = db.query(MedicalReport).filter(MedicalReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")

    # Authorization Check
    is_authorized = False
    if current_user.role == "patient" and report.patient_id == current_user.id:
        is_authorized = True
    elif current_user.role == "doctor":
        share_exists = db.query(ReportShare).filter(
            ReportShare.report_id == report.id, 
            ReportShare.doctor_id == current_user.id
        ).first()
        if share_exists:
            is_authorized = True
            
    if not is_authorized:
        raise HTTPException(status_code=403, detail="Not authorized to access this report.")

    file_path = os.path.join(STORAGE_DIR, report.storage_filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File is missing from storage.")

    return FileResponse(
        path=file_path, 
        filename=report.original_filename, 
        media_type=report.mime_type
    )

@router.post("/{report_id}/share", response_model=ReportShareResponse)
def share_report(
    report_id: int, 
    payload: ShareRequest,
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_patient)
):
    """Patient feature: Share report with a doctor."""
    report = db.query(MedicalReport).filter(MedicalReport.id == report_id, MedicalReport.patient_id == current_user.id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found or not owned by you.")
        
    # Verify doctor exists
    doctor = db.query(User).filter(User.id == payload.doctor_id, User.role == "doctor").first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found.")
        
    # Check if already shared
    existing = db.query(ReportShare).filter(
        ReportShare.report_id == report.id, 
        ReportShare.doctor_id == doctor.id
    ).first()
    
    if existing:
        return ReportShareResponse(
            doctor_id=doctor.id,
            doctor_name=doctor.full_name,
            shared_at=existing.shared_at
        )
        
    new_share = ReportShare(report_id=report.id, doctor_id=doctor.id)
    db.add(new_share)
    db.commit()
    db.refresh(new_share)
    
    return ReportShareResponse(
        doctor_id=doctor.id,
        doctor_name=doctor.full_name,
        shared_at=new_share.shared_at
    )

@router.delete("/{report_id}/share/{doctor_id}")
def revoke_share(
    report_id: int, 
    doctor_id: int,
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_patient)
):
    """Patient feature: Revoke sharing."""
    report = db.query(MedicalReport).filter(MedicalReport.id == report_id, MedicalReport.patient_id == current_user.id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found or not owned by you.")
        
    share = db.query(ReportShare).filter(
        ReportShare.report_id == report.id, 
        ReportShare.doctor_id == doctor_id
    ).first()
    
    if not share:
        raise HTTPException(status_code=404, detail="Share record not found.")
        
    db.delete(share)
    db.commit()
    
    return {"message": "Sharing revoked successfully."}
