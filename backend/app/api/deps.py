from typing import List, Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_token
from app.models.user import User, RevokedToken

security = HTTPBearer()

# Multilingual error messages mapping
AUTH_ERRORS = {
    "invalid_token": {
        "eng": "Invalid or expired authentication token. Please log in again.",
        "tel": "చెల్లని లేదా గడువు ముగిసిన ప్రామాణీకరణ టోకెన్. దయచేసి మళ్లీ లాగిన్ అవ్వండి.",
        "hin": "अमान्य या समाप्त प्रमाणीकरण टोकन। कृपया पुनः लॉग इन करें।"
    },
    "user_inactive": {
        "eng": "Your account has been deactivated. Please contact support.",
        "tel": "మీ ఖాతా నిష్క్రియం చేయబడింది. దయచేసి మద్దతును సంప్రదించండి.",
        "hin": "आपका खाता निष्क्रिय कर दिया गया है। कृपया सहायता से संपर्क करें।"
    },
    "forbidden_role": {
        "eng": "Access forbidden: You do not have the required role to access this medical resource.",
        "tel": "యాక్సెస్ నిషేధించబడింది: ఈ వైద్య వనరును యాక్సెస్ చేయడానికి అవసరమైన అనుమతి మీకు లేదు.",
        "hin": "पहुंच अस्वीकृत: आपके पास इस चिकित्सा संसाधन तक पहुंचने की अनुमति नहीं है।"
    },
    "patient_data_access_denied": {
        "eng": "Access denied: Patients are strictly prohibited from accessing other patients' medical records.",
        "tel": "యాక్సెస్ తిరస్కరించబడింది: రోగులు ఇతర రోగుల వైద్య రికార్డులను యాక్సెస్ చేయడం ఖచ్చితంగా నిషేధించబడింది.",
        "hin": "पहुंच अस्वीकृत: मरीजों को अन्य मरीजों के चिकित्सा रिकॉर्ड देखने की अनुमति नहीं है।"
    }
}

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Extract and validate JWT Bearer token, returning the current user."""
    token = credentials.credentials
    try:
        payload = decode_token(token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=AUTH_ERRORS["invalid_token"]["eng"],
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Ensure token is an access token, not a refresh token
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type. Access token expected.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Check token revocation (blacklist check)
    jti = payload.get("jti")
    if jti:
        revoked = db.query(RevokedToken).filter(RevokedToken.jti == jti).first()
        if revoked:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been revoked upon logout. Please log in again.",
                headers={"WWW-Authenticate": "Bearer"}
            )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=AUTH_ERRORS["invalid_token"]["eng"],
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account no longer exists.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not user.is_active:
        user_lang = getattr(user, "preferred_language", "eng")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=AUTH_ERRORS["user_inactive"].get(user_lang, AUTH_ERRORS["user_inactive"]["eng"])
        )

    return user

def require_role(allowed_roles: List[str]) -> Callable:
    """Dependency factory checking user role permissions."""
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            user_lang = current_user.preferred_language or "eng"
            err_msg = AUTH_ERRORS["forbidden_role"].get(user_lang, AUTH_ERRORS["forbidden_role"]["eng"])
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"{err_msg} Required: {allowed_roles}. Your role: {current_user.role}."
            )
        return current_user
    return role_checker

# Role-specific dependency shortcuts
require_patient = require_role(["patient"])
require_doctor = require_role(["doctor"])
require_admin = require_role(["admin"])
require_doctor_or_admin = require_role(["doctor", "admin"])

def verify_patient_access(patient_id: int, current_user: User):
    """Enforces strict patient isolation: patients cannot view other patients' data."""
    if current_user.role == "patient" and current_user.id != patient_id:
        user_lang = current_user.preferred_language or "eng"
        err_msg = AUTH_ERRORS["patient_data_access_denied"].get(
            user_lang,
            AUTH_ERRORS["patient_data_access_denied"]["eng"]
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=err_msg
        )
