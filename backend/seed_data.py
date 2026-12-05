import os
import sys
import asyncio
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta

# Setup paths for importing app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__))))

from app.core.database import SessionLocal, engine
from app.core.security import hash_password
from app.models.user import User, PatientProfile, DoctorProfile
from app.models.appointment import Appointment

def seed_database():
    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(User).filter(User.email == "patient1@test.com").first():
            print("Database already seeded. Skipping.")
            return

        print("Seeding synthetic users and doctors...")

        # Create Patient 1
        p1 = User(
            email="patient1@test.com",
            hashed_password=hash_password("SecurePass123!"),
            role="patient",
            full_name="Ramesh Kumar",
            phone="9876543210",
            preferred_language="tel"
        )
        db.add(p1)
        
        # Create Patient 2
        p2 = User(
            email="patient2@test.com",
            hashed_password=hash_password("SecurePass123!"),
            role="patient",
            full_name="Sunita Devi",
            phone="9876543211",
            preferred_language="hin"
        )
        db.add(p2)

        # Create Doctor 1
        d1 = User(
            email="doctor1@test.com",
            hashed_password=hash_password("SecurePass123!"),
            role="doctor",
            full_name="Dr. Priya Sharma",
            phone="9876543212",
            preferred_language="eng"
        )
        db.add(d1)
        
        # Create Doctor 2
        d2 = User(
            email="doctor2@test.com",
            hashed_password=hash_password("SecurePass123!"),
            role="doctor",
            full_name="Dr. Anand Verma",
            phone="9876543213",
            preferred_language="eng"
        )
        db.add(d2)

        db.commit()
        db.refresh(p1)
        db.refresh(p2)
        db.refresh(d1)
        db.refresh(d2)

        # Add Profiles
        db.add(PatientProfile(user_id=p1.id, blood_group="O+", date_of_birth="1980-05-14", gender="Male"))
        db.add(PatientProfile(user_id=p2.id, blood_group="A+", date_of_birth="1992-10-21", gender="Female"))
        
        db.add(DoctorProfile(
            user_id=d1.id, 
            specialization="General Medicine", 
            license_number="LIC-MED-1001",
            experience_years=10,
            languages_spoken=["eng", "tel", "hin"],
            consultation_fee=500.0,
            bio="Experienced general physician."
        ))
        
        db.add(DoctorProfile(
            user_id=d2.id, 
            specialization="Pulmonology", 
            license_number="LIC-MED-1002",
            experience_years=15,
            languages_spoken=["eng", "hin"],
            consultation_fee=800.0,
            bio="Specialist in respiratory diseases."
        ))

        db.commit()
        
        # Add a couple of synthetic appointments
        now = datetime.now(timezone.utc)
        
        db.add(Appointment(
            patient_id=p1.id,
            doctor_id=d1.id,
            appointment_time=now + timedelta(days=1, hours=2),
            status="scheduled",
            reason="Fever and cough"
        ))
        
        db.add(Appointment(
            patient_id=p2.id,
            doctor_id=d2.id,
            appointment_time=now + timedelta(days=2, hours=4),
            status="pending",
            reason="Breathing difficulty"
        ))
        
        db.commit()
        
        print("Database seeding completed successfully.")

    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
