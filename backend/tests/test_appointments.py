import os
import sys
import pytest
from datetime import datetime, timezone, timedelta

# Insert the backend directory so app.* imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.models.user import User, PatientProfile, DoctorProfile
from app.models.appointment import Appointment
from app.core.security import hash_password

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

Base.metadata.create_all(bind=test_engine)

from app.main import app

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module", autouse=True)
def setup_test_data():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    
    # Create test users
    patient = User(email="testpatient@test.com", hashed_password=hash_password("Pass123!"), role="patient", full_name="Test Patient")
    doctor = User(email="testdoctor@test.com", hashed_password=hash_password("Pass123!"), role="doctor", full_name="Test Doctor")
    
    db.add(patient)
    db.add(doctor)
    db.commit()
    db.refresh(patient)
    db.refresh(doctor)
    
    db.add(PatientProfile(user_id=patient.id))
    db.add(DoctorProfile(user_id=doctor.id, specialization="General", license_number="LIC-123", experience_years=5))
    db.commit()
    
    db.close()
    yield

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def get_token(client, email, password="Pass123!"):
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    return resp.json()["access_token"]

def get_patient_token(client):
    return get_token(client, "testpatient@test.com")

def get_doctor_token(client):
    return get_token(client, "testdoctor@test.com")

class TestAppointments:
    def test_get_available_doctors(self, client):
        token = get_patient_token(client)
        resp = client.get("/api/appointments/doctors", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        docs = resp.json()
        assert len(docs) >= 1
        assert "Test Doctor" in [d["full_name"] for d in docs]

    def test_book_appointment(self, client):
        token = get_patient_token(client)
        docs_resp = client.get("/api/appointments/doctors", headers={"Authorization": f"Bearer {token}"})
        doc_id = docs_resp.json()[0]["id"]
        
        future_time = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        
        resp = client.post(
            "/api/appointments",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "doctor_id": doc_id,
                "appointment_time": future_time,
                "reason": "Checkup"
            }
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "pending"
        assert data["doctor_id"] == doc_id
        assert data["reason"] == "Checkup"
        
        # Test Double Booking
        resp2 = client.post(
            "/api/appointments",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "doctor_id": doc_id,
                "appointment_time": future_time,
                "reason": "Double book test"
            }
        )
        assert resp2.status_code == 409
        
    def test_get_appointments(self, client):
        token = get_patient_token(client)
        resp = client.get("/api/appointments", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert len(resp.json()) >= 1
        
    def test_doctor_update_status(self, client):
        p_token = get_patient_token(client)
        resp = client.get("/api/appointments", headers={"Authorization": f"Bearer {p_token}"})
        app_id = resp.json()[0]["id"]
        
        d_token = get_doctor_token(client)
        patch_resp = client.patch(
            f"/api/appointments/{app_id}/status",
            headers={"Authorization": f"Bearer {d_token}"},
            json={"status": "scheduled"}
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["status"] == "scheduled"
