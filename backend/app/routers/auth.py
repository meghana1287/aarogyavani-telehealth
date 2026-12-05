from typing import Optional, List
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.models.user import User, PatientProfile, DoctorProfile, RevokedToken
from app.schemas.auth import (
    PatientRegisterRequest,
    DoctorRegisterRequest,
    LoginRequest,
    TokenResponse,
    TokenRefreshRequest,
    UserResponse,
    MessageResponse
)
from app.api.deps import (
    get_current_user,
    require_patient,
    require_doctor,
    require_admin,
    verify_patient_access,
    security
)
from fastapi.security import HTTPAuthorizationCredentials

router = APIRouter(prefix="/auth", tags=["Authentication & Access Control"])

LOGIN_MESSAGES = {
    "invalid_credentials": {
        "eng": "Incorrect email or password. Please verify your credentials.",
        "tel": "తప్పుడు ఈమెయిల్ లేదా పాస్‌వర్డ్. దయచేసి వివరాలను సరిచూసుకోండి.",
        "hin": "गलत ईमेल या पासवर्ड। कृपया अपनी साख सत्यापित करें।",
        "mar": "चुकीचा ईमेल किंवा पासवर्ड. कृपया तुमचे तपशील तपासा.",
        "kan": "ತಪ್ಪಾದ ಇಮೇಲ್ ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್. ದಯವಿಟ್ಟು ವಿವರಗಳನ್ನು ಪರಿಶೀಲಿಸಿ."
    },
    "email_exists": {
        "eng": "An account with this email address already exists.",
        "tel": "ఈ ఈమెయిల్ చిరునామాతో ఇప్పటికే ఒక ఖాతా ఉంది.",
        "hin": "इस ईमेल पते के साथ पहले से ही एक खाता मौजूद है।",
        "mar": "या ईमेल पत्त्यासह आधीच एक खाते अस्तित्वात आहे.",
        "kan": "ಈ ಇಮೇಲ್ ವಿಳಾಸದೊಂದಿಗೆ ಈಗಾಗಲೇ ಖಾತೆಯೊಂದು ಅಸ್ತಿತ್ವದಲ್ಲಿದೆ."
    },
    "license_exists": {
        "eng": "A doctor account with this medical license number already exists.",
        "tel": "ఈ మెడికల్ లైసెన్స్ నంబర్‌తో ఇప్పటికే ఒక వైద్యుల ఖాతా ఉంది.",
        "hin": "इस मेडिकल लाइसेंस नंबर के साथ पहले से ही एक डॉक्टर खाता मौजूद है।",
        "mar": "या वैद्यकीय परवाना क्रमांकासह आधीच एक डॉक्टर खाते अस्तित्वात आहे.",
        "kan": "ಈ ವೈದ್ಯಕೀಯ ಪರವಾನಗಿ ಸಂಖ್ಯೆಯೊಂದಿಗೆ ಈಗಾಗಲೇ ವೈದ್ಯರ ಖಾತೆಯೊಂದು ಅಸ್ತಿತ್ವದಲ್ಲಿದೆ."
    },
    "logout_success": {
        "eng": "You have been logged out securely.",
        "tel": "మీరు సురక్షితంగా లాగౌట్ అయ్యారు.",
        "hin": "आप सफलतापूर्वक लॉग आउट हो गए हैं।",
        "mar": "तुम्ही सुरक्षितपणे लॉग आउट झाला आहात.",
        "kan": "ನೀವು ಯಶಸ್ವಿಯಾಗಿ ಲಾಗ್‌ಔಟ್ ಆಗಿದ್ದೀರಿ."
    }
}

@router.post("/register/patient", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_patient(payload: PatientRegisterRequest, db: Session = Depends(get_db)):
    """Registers a new patient with encrypted password and default language."""
    # Check email duplicate
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        msg = LOGIN_MESSAGES["email_exists"].get(payload.preferred_language, LOGIN_MESSAGES["email_exists"]["eng"])
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)

    # Create User
    new_user = User(
        email=payload.email.lower(),
        hashed_password=hash_password(payload.password),
        role="patient",
        full_name=payload.full_name,
        phone=payload.phone,
        preferred_language=payload.preferred_language,
        is_active=True
    )
    db.add(new_user)
    db.flush() # Flush to populate new_user.id

    # Create PatientProfile
    profile = PatientProfile(
        user_id=new_user.id,
        blood_group=payload.blood_group,
        date_of_birth=payload.date_of_birth,
        gender=payload.gender,
        height_cm=payload.height_cm,
        weight_kg=payload.weight_kg,
        medical_history_notes=payload.medical_history_notes,
        allergies=payload.allergies or [],
        emergency_contact_name=payload.emergency_contact_name,
        emergency_contact_phone=payload.emergency_contact_phone
    )
    db.add(profile)
    db.commit()
    db.refresh(new_user)

    # Generate tokens
    access_token = create_access_token(new_user.id, new_user.email, new_user.role, new_user.preferred_language)
    refresh_token = create_refresh_token(new_user.id)

    return TokenResponse.from_user(new_user, access_token, refresh_token)


@router.post("/register/doctor", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_doctor(payload: DoctorRegisterRequest, db: Session = Depends(get_db)):
    """Registers a new medical doctor with verified license number and credentials."""
    # Check email duplicate
    if db.query(User).filter(User.email == payload.email.lower()).first():
        msg = LOGIN_MESSAGES["email_exists"].get(payload.preferred_language, LOGIN_MESSAGES["email_exists"]["eng"])
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)

    # Check license number duplicate
    if db.query(DoctorProfile).filter(DoctorProfile.license_number == payload.license_number).first():
        msg = LOGIN_MESSAGES["license_exists"].get(payload.preferred_language, LOGIN_MESSAGES["license_exists"]["eng"])
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)

    # Create User
    new_user = User(
        email=payload.email.lower(),
        hashed_password=hash_password(payload.password),
        role="doctor",
        full_name=payload.full_name,
        phone=payload.phone,
        preferred_language=payload.preferred_language,
        is_active=True
    )
    db.add(new_user)
    db.flush()

    # Create DoctorProfile
    doc_profile = DoctorProfile(
        user_id=new_user.id,
        license_number=payload.license_number,
        specialization=payload.specialization,
        experience_years=payload.get_experience_years(),
        languages_spoken=payload.languages_spoken,
        consultation_fee=payload.consultation_fee,
        bio=payload.bio,
        is_available=True
    )
    db.add(doc_profile)
    db.commit()
    db.refresh(new_user)

    access_token = create_access_token(new_user.id, new_user.email, new_user.role, new_user.preferred_language)
    refresh_token = create_refresh_token(new_user.id)

    return TokenResponse.from_user(new_user, access_token, refresh_token)



@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticates patient or doctor using email and password, returning JWT pair."""
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        # Default to English unless user found
        user_lang = user.preferred_language if user else "eng"
        err_msg = LOGIN_MESSAGES["invalid_credentials"].get(user_lang, LOGIN_MESSAGES["invalid_credentials"]["eng"])
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=err_msg,
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated."
        )

    access_token = create_access_token(user.id, user.email, user.role, user.preferred_language)
    refresh_token = create_refresh_token(user.id)

    return TokenResponse.from_user(user, access_token, refresh_token)


@router.post("/refresh")
def refresh_token(payload: TokenRefreshRequest, db: Session = Depends(get_db)):
    """Issues a new access token using a valid refresh token."""
    try:
        decoded = decode_token(payload.refresh_token)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    if decoded.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token is not a refresh token")

    user_id = decoded.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User invalid or inactive")

    new_access_token = create_access_token(user.id, user.email, user.role, user.preferred_language)
    return {"access_token": new_access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Retrieves authenticated user profile and role details."""
    return UserResponse.model_validate(current_user)

@router.post("/logout", response_model=MessageResponse)
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Securely logs out the user by blacklisting the active JWT token JTI."""
    token = credentials.credentials
    try:
        payload = decode_token(token)
        jti = payload.get("jti")
        if jti:
            revocation = RevokedToken(jti=jti)
            db.add(revocation)
            db.commit()
    except Exception:
        pass

    user_lang = current_user.preferred_language or "eng"
    msg = LOGIN_MESSAGES["logout_success"].get(user_lang, LOGIN_MESSAGES["logout_success"]["eng"])
    return MessageResponse(message="Logged out successfully", localized_message=msg)

# Protected Test Endpoints Demonstrating RBAC & Patient Isolation
@router.get("/patient-only-test", dependencies=[Depends(require_patient)])
def patient_only_endpoint(current_user: User = Depends(get_current_user)):
    """Demonstrates patient-only protected route."""
    return {"status": "success", "message": f"Welcome patient {current_user.full_name}"}

@router.get("/doctor-only-test", dependencies=[Depends(require_doctor)])
def doctor_only_endpoint(current_user: User = Depends(get_current_user)):
    """Demonstrates doctor-only protected route."""
    return {"status": "success", "message": f"Welcome doctor {current_user.full_name}"}

@router.get("/patients/{patient_id}/records")
def get_patient_records(
    patient_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Enforces patient data isolation: patients can only access their own records; doctors can review any assigned patient."""
    verify_patient_access(patient_id, current_user)
    
    target_user = db.query(User).filter(User.id == patient_id).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient record not found")
        
    return {
        "patient_id": target_user.id,
        "name": target_user.full_name,
        "email": target_user.email,
        "preferred_language": target_user.preferred_language,
        "clinical_notes": "Sample synthetic medical intake record."
    }


# ── Admin Registration (Demo) ─────────────────────────────────────────────────
@router.post("/register/admin", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_admin(payload: LoginRequest, db: Session = Depends(get_db)):
    """Register a demo admin account. For demonstration purposes only.
    Disabled unless ALLOW_ADMIN_REGISTRATION=true, so strangers cannot make themselves admin."""
    if not settings.ALLOW_ADMIN_REGISTRATION:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin registration is disabled on this server."
        )
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="An account with this email already exists.")

    new_user = User(
        email=payload.email.lower(),
        hashed_password=hash_password(payload.password),
        role="admin",
        full_name="Admin",
        preferred_language="eng",
        is_active=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    access_token = create_access_token(new_user.id, new_user.email, new_user.role, new_user.preferred_language)
    refresh_token = create_refresh_token(new_user.id)
    return TokenResponse.from_user(new_user, access_token, refresh_token)


# ── Patient Profile Update ────────────────────────────────────────────────────

class PatientProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    preferred_language: Optional[str] = Field(None, pattern="^(eng|tel|hin)$")
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    height_cm: Optional[float] = Field(None, gt=0, le=300)
    weight_kg: Optional[float] = Field(None, gt=0, le=500)
    blood_group: Optional[str] = None
    medical_history_notes: Optional[str] = None
    allergies: Optional[List[str]] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None

@router.put("/profile/patient", response_model=UserResponse)
def update_patient_profile(
    payload: PatientProfileUpdateRequest,
    current_user: User = Depends(require_patient),
    db: Session = Depends(get_db)
):
    """Update the authenticated patient's profile information."""
    if payload.full_name is not None:
        current_user.full_name = payload.full_name
    if payload.phone is not None:
        current_user.phone = payload.phone
    if payload.preferred_language is not None:
        current_user.preferred_language = payload.preferred_language

    profile = current_user.patient_profile
    if profile:
        if payload.date_of_birth is not None:
            profile.date_of_birth = payload.date_of_birth
        if payload.gender is not None:
            profile.gender = payload.gender
        if payload.height_cm is not None:
            profile.height_cm = payload.height_cm
        if payload.weight_kg is not None:
            profile.weight_kg = payload.weight_kg
        if payload.blood_group is not None:
            profile.blood_group = payload.blood_group
        if payload.medical_history_notes is not None:
            profile.medical_history_notes = payload.medical_history_notes
        if payload.allergies is not None:
            profile.allergies = payload.allergies
        if payload.emergency_contact_name is not None:
            profile.emergency_contact_name = payload.emergency_contact_name
        if payload.emergency_contact_phone is not None:
            profile.emergency_contact_phone = payload.emergency_contact_phone

    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)
