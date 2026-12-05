import os
import sys

# Insert the backend directory so app.* imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Import Base and models BEFORE importing the app so metadata is populated
from app.core.database import Base, get_db
from app.models.user import User, PatientProfile, DoctorProfile, RevokedToken  # noqa: F401

# ── In-memory SQLite database for tests ──────────────────────────────────────
# StaticPool ensures every test session reuses the same in-memory connection,
# so tables created with create_all() are visible to all subsequent queries.
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Create all tables on the test engine BEFORE the FastAPI app is imported
Base.metadata.create_all(bind=test_engine)

# NOW import the FastAPI app (its module-level create_all runs on the prod engine,
# but we override get_db so tests always use TestingSessionLocal)
from app.main import app  # noqa: E402


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session")
def client():
    """TestClient wired to the in-memory test DB."""
    with TestClient(app) as c:
        yield c



# ── Test Data ─────────────────────────────────────────────────────────────────
PATIENT_DATA = {
    "full_name": "Test Patient",
    "email": "patient@test.com",
    "password": "SecurePass123!",
    "preferred_language": "eng",
}

DOCTOR_DATA = {
    "full_name": "Dr. Test Doctor",
    "email": "doctor@test.com",
    "password": "SecurePass123!",
    "preferred_language": "eng",
    "specialization": "General Medicine",
    "license_number": "LIC-TEST-001",
    "experience_years": 5,
    "languages_spoken": ["eng"],
}


# ── Registration Tests ─────────────────────────────────────────────────────────
class TestPatientRegistration:
    def test_register_patient_success(self, client):
        """Patient registration should return 201 with token pair."""
        response = client.post("/api/auth/register/patient", json=PATIENT_DATA)
        assert response.status_code == 201, response.text
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["role"] == "patient"

    def test_register_patient_duplicate_email(self, client):
        """Duplicate email registration should return 400."""
        response = client.post("/api/auth/register/patient", json=PATIENT_DATA)
        assert response.status_code == 400
        assert "already" in response.json()["detail"].lower()

    def test_register_patient_invalid_email(self, client):
        """Invalid email format should return 422."""
        bad_data = {**PATIENT_DATA, "email": "not-an-email", "password": "Pass123!@"}
        response = client.post("/api/auth/register/patient", json=bad_data)
        assert response.status_code == 422

    def test_register_patient_short_password(self, client):
        """Password shorter than 8 chars should return 422."""
        bad_data = {**PATIENT_DATA, "email": "new@test.com", "password": "123"}
        response = client.post("/api/auth/register/patient", json=bad_data)
        assert response.status_code == 422


class TestDoctorRegistration:
    def test_register_doctor_success(self, client):
        """Doctor registration should return 201 with token pair and role='doctor'."""
        response = client.post("/api/auth/register/doctor", json=DOCTOR_DATA)
        assert response.status_code == 201, response.text
        data = response.json()
        assert "access_token" in data
        assert data["role"] == "doctor"

    def test_register_doctor_duplicate_email(self, client):
        """Duplicate doctor email should return 400."""
        response = client.post("/api/auth/register/doctor", json=DOCTOR_DATA)
        assert response.status_code == 400


# ── Login Tests ───────────────────────────────────────────────────────────────
class TestLogin:
    def test_login_patient_success(self, client):
        """Login with valid patient credentials should return 200 with token pair."""
        response = client.post(
            "/api/auth/login",
            json={"email": PATIENT_DATA["email"], "password": PATIENT_DATA["password"]},
        )
        assert response.status_code == 200, response.text
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["role"] == "patient"

    def test_login_doctor_success(self, client):
        """Login with valid doctor credentials should return 200."""
        response = client.post(
            "/api/auth/login",
            json={"email": DOCTOR_DATA["email"], "password": DOCTOR_DATA["password"]},
        )
        assert response.status_code == 200, response.text
        assert response.json()["role"] == "doctor"

    def test_login_wrong_password(self, client):
        """Wrong password should return 401."""
        response = client.post(
            "/api/auth/login",
            json={"email": PATIENT_DATA["email"], "password": "WrongPassword!"},
        )
        assert response.status_code == 401
        assert "detail" in response.json()

    def test_login_nonexistent_email(self, client):
        """Login with unknown email returns 401 (not 404) to prevent email enumeration."""
        response = client.post(
            "/api/auth/login",
            json={"email": "nobody@test.com", "password": "SomePass123!"},
        )
        assert response.status_code == 401

    def test_login_missing_fields(self, client):
        """Missing password field should return 422."""
        response = client.post("/api/auth/login", json={"email": "patient@test.com"})
        assert response.status_code == 422


# ── Helpers to get tokens ─────────────────────────────────────────────────────
def get_patient_token(client) -> str:
    r = client.post(
        "/api/auth/login",
        json={"email": PATIENT_DATA["email"], "password": PATIENT_DATA["password"]},
    )
    assert r.status_code == 200
    return r.json()["access_token"]


def get_doctor_token(client) -> str:
    r = client.post(
        "/api/auth/login",
        json={"email": DOCTOR_DATA["email"], "password": DOCTOR_DATA["password"]},
    )
    assert r.status_code == 200
    return r.json()["access_token"]


def get_patient_id(client, token: str) -> int:
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    return r.json()["id"]


# ── Protected Endpoint Tests ──────────────────────────────────────────────────
class TestProtectedEndpoints:
    def test_get_me_with_valid_token(self, client):
        """GET /api/auth/me should return user info for valid token."""
        token = get_patient_token(client)
        response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == PATIENT_DATA["email"]
        assert data["role"] == "patient"
        assert "hashed_password" not in data

    def test_get_me_without_token(self, client):
        """GET /api/auth/me without token should return 401."""
        response = client.get("/api/auth/me")
        assert response.status_code == 401

    def test_get_me_with_invalid_token(self, client):
        """GET /api/auth/me with garbage token should return 401."""
        response = client.get("/api/auth/me", headers={"Authorization": "Bearer garbage.token.here"})
        assert response.status_code == 401

    def test_patient_cannot_access_doctor_endpoint(self, client):
        """Patient token on doctor-only endpoint should return 403."""
        token = get_patient_token(client)
        response = client.get(
            "/api/auth/doctor-only-test",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 403

    def test_doctor_can_access_doctor_endpoint(self, client):
        """Doctor token on doctor-only endpoint should return 200."""
        token = get_doctor_token(client)
        response = client.get(
            "/api/auth/doctor-only-test",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200

    def test_patient_cannot_access_another_patients_records(self, client):
        """Register a second patient, then try to access the first patient's records."""
        # Register second patient
        second_resp = client.post(
            "/api/auth/register/patient",
            json={
                "full_name": "Second Patient",
                "email": "second_patient@test.com",
                "password": "SecurePass123!",
                "preferred_language": "hin",
            },
        )
        assert second_resp.status_code == 201
        second_token = second_resp.json()["access_token"]

        # Get first patient's ID
        first_token = get_patient_token(client)
        first_id = get_patient_id(client, first_token)

        # Second patient tries to access first patient's records — must be 403
        response = client.get(
            f"/api/auth/patients/{first_id}/records",
            headers={"Authorization": f"Bearer {second_token}"},
        )
        assert response.status_code == 403

    def test_doctor_can_access_any_patients_records(self, client):
        """Doctor can access any patient's records."""
        doctor_token = get_doctor_token(client)
        patient_token = get_patient_token(client)
        patient_id = get_patient_id(client, patient_token)
        response = client.get(
            f"/api/auth/patients/{patient_id}/records",
            headers={"Authorization": f"Bearer {doctor_token}"},
        )
        assert response.status_code == 200


# ── Logout / Token Blacklist Tests ────────────────────────────────────────────
class TestLogout:
    def test_logout_success(self, client):
        """Logout should blacklist the token's jti so subsequent use returns 401."""
        # Login to get a fresh token
        login_resp = client.post(
            "/api/auth/login",
            json={"email": PATIENT_DATA["email"], "password": PATIENT_DATA["password"]},
        )
        token = login_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Logout
        response = client.post("/api/auth/logout", headers=headers)
        assert response.status_code == 200

        # Using the same token again should now return 401 (blacklisted)
        response2 = client.get("/api/auth/me", headers=headers)
        assert response2.status_code == 401

    def test_logout_without_token(self, client):
        """Logout without a token should return 401."""
        response = client.post("/api/auth/logout")
        assert response.status_code == 401


# ── Token Refresh Tests ───────────────────────────────────────────────────────
class TestTokenRefresh:
    def test_refresh_token_success(self, client):
        """A valid refresh token should return a new access token."""
        login_resp = client.post(
            "/api/auth/login",
            json={"email": PATIENT_DATA["email"], "password": PATIENT_DATA["password"]},
        )
        data = login_resp.json()
        refresh_token = data["refresh_token"]

        refresh_resp = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
        assert refresh_resp.status_code == 200
        new_data = refresh_resp.json()
        assert "access_token" in new_data

    def test_refresh_token_invalid(self, client):
        """An invalid refresh token should return 401."""
        response = client.post("/api/auth/refresh", json={"refresh_token": "bad.refresh.token"})
        assert response.status_code == 401
