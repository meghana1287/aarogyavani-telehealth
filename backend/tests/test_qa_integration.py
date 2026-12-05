import os
import sys
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.models.user import User, PatientProfile, DoctorProfile
from app.core.security import hash_password
from app.main import app

# Database Setup for Integration Tests
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module", autouse=True)
def setup_test_data():
    db = TestingSessionLocal()
    # 1. Create Patient
    patient = User(email="patient_qa@test.com", hashed_password=hash_password("QaPass123!"), role="patient", full_name="QA Patient")
    # 2. Create Doctor
    doctor = User(email="doctor_qa@test.com", hashed_password=hash_password("QaPass123!"), role="doctor", full_name="QA Doctor")
    
    db.add(patient)
    db.add(doctor)
    db.commit()
    db.refresh(patient)
    db.refresh(doctor)
    
    db.add(PatientProfile(user_id=patient.id))
    db.add(DoctorProfile(user_id=doctor.id, specialization="QA Specialist", license_number="QA-999"))
    db.commit()
    db.close()
    yield

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def get_token(client, email, password):
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    return resp.json()["access_token"]

class TestIntegrationQA:
    
    # --- SECURITY & AUTHENTICATION TESTS ---
    def test_invalid_credentials(self, client):
        resp = client.post("/api/auth/login", json={"email": "patient_qa@test.com", "password": "WrongPassword!"})
        assert resp.status_code == 401
        assert "Incorrect email or password" in resp.json()["detail"]

    def test_duplicate_registration(self, client):
        resp = client.post("/api/auth/register/patient", json={
            "email": "patient_qa@test.com", 
            "password": "NewPassword123!", 
            "role": "patient",
            "full_name": "Clone Patient"
        })
        assert resp.status_code == 400
        assert "already exists" in resp.json()["detail"]

    def test_role_based_access_control(self, client):
        # Patient tries to access doctor dashboard
        token = get_token(client, "patient_qa@test.com", "QaPass123!")
        resp = client.get("/api/dashboard/doctor", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 403
        assert "Access forbidden" in resp.json()["detail"]
        
    def test_unauthorized_token_tampering(self, client):
        # Send fake JWT
        resp = client.get("/api/dashboard/patient", headers={"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.fake_payload.fake_signature"})
        assert resp.status_code == 401
        assert "Invalid or expired" in resp.json()["detail"]

    # --- ML & SYMPTOM ANALYSIS TESTS ---
    def test_ml_unclear_symptoms(self, client):
        token = get_token(client, "patient_qa@test.com", "QaPass123!")
        
        # Send gibberish to test the ML confidence threshold (<40%)
        resp = client.post(
            "/api/symptoms/analyze", 
            headers={"Authorization": f"Bearer {token}"},
            json={"text": "xyz123 blah blah nothing makes sense", "language": "en"}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data.get("overall_urgency") == "routine" or data.get("is_emergency", False) is False

    def test_ml_known_symptoms_telugu(self, client):
        token = get_token(client, "patient_qa@test.com", "QaPass123!")
        
        resp = client.post(
            "/api/symptoms/analyze", 
            headers={"Authorization": f"Bearer {token}"},
            json={"text": "చాలా అలసట మరియు తలనొప్పిగా ఉంది", "language": "te"}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "overall_urgency" in data or "risk_tier" in data

