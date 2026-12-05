import os
import re

file_path = "seed_demo_data.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# I will completely rewrite seed_demo_data.py to use a wider array of doctors.
new_seed_content = """import os
import random
from app.core.database import SessionLocal, engine, Base
from app.models.user import User, PatientProfile, DoctorProfile
from app.core.security import hash_password

SPECIALTIES = [
    "General Physician", "Dermatologist", "Cardiologist", "Pulmonologist", 
    "Gastroenterologist", "Neurologist", "Orthopedist", "ENT Specialist", 
    "Gynecologist", "Pediatrician", "Endocrinologist", "Ophthalmologist", 
    "Psychiatrist", "Infectious Disease Specialist", "Rheumatologist"
]

CITIES = ["Hyderabad", "Delhi", "Mumbai", "Bangalore", "Chennai"]
HOSPITALS = ["Apollo Hospitals", "Fortis Hospital", "Max Super Speciality", "AIIMS", "Care Hospitals"]

FIRST_NAMES = ["Amit", "Sneha", "Rahul", "Priya", "Vikram", "Anjali", "Rohan", "Neha", "Arjun", "Pooja", "Suresh", "Kavita", "Ramesh", "Deepa", "Sanjay"]
LAST_NAMES = ["Sharma", "Verma", "Patel", "Reddy", "Rao", "Singh", "Kumar", "Gupta", "Das", "Joshi", "Deshmukh", "Menon", "Iyer", "Nair"]

def generate_doctors(db):
    print("Generating synthetic doctors...")
    doc_count = 0
    for specialty in SPECIALTIES:
        for i in range(4):  # 4 doctors per specialty = 60 doctors
            doc_count += 1
            fname = random.choice(FIRST_NAMES)
            lname = random.choice(LAST_NAMES)
            email = f"dr.{fname.lower()}.{lname.lower()}{doc_count}@demo.com"
            
            doc = User(
                email=email,
                hashed_password=hash_password("DemoPass123!"),
                role="doctor",
                full_name=f"Dr. {fname} {lname}",
                phone=f"9876543{doc_count:03d}",
                preferred_language=random.choice(["eng", "tel", "hin"]),
                is_active=True
            )
            db.add(doc)
            db.flush() # get doc.id
            
            profile = DoctorProfile(
                user_id=doc.id,
                specialization=specialty,
                license_number=f"MED{2000+doc_count:04d}",
                experience_years=random.randint(2, 25),
                languages_spoken=["eng", random.choice(["tel", "hin"])],
                consultation_fee=float(random.choice([500, 800, 1000, 1500])),
                is_available=True,
                bio=f"Experienced {specialty} committed to excellent patient care.",
                hospital_clinic=random.choice(HOSPITALS),
                city=random.choice(CITIES),
                consultation_type=random.choice(["online", "in-person", "both"]),
                available_days=["Mon", "Tue", "Wed", "Thu", "Fri"],
                available_time_slots=["10:00 AM", "11:00 AM", "02:00 PM", "04:00 PM"],
                rating=round(random.uniform(3.8, 5.0), 1)
            )
            db.add(profile)
    print(f"Created {doc_count} synthetic doctors.")

def main():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    print("Creating Demo Patient...")
    patient = User(
        email="patient@demo.com",
        hashed_password=hash_password("DemoPass123!"),
        role="patient",
        full_name="Demo Patient",
        phone="9999999999",
        preferred_language="eng",
        is_active=True
    )
    db.add(patient)
    db.flush()
    patient_profile = PatientProfile(
        user_id=patient.id,
        date_of_birth="1990-01-01",
        gender="Male",
        blood_group="O+",
        emergency_contact_name="Emergency Contact",
        emergency_contact_phone="9999999998"
    )
    db.add(patient_profile)

    print("Creating Demo Admin...")
    admin = User(
        email="admin@demo.com",
        hashed_password=hash_password("DemoPass123!"),
        role="admin",
        full_name="Demo Admin",
        phone="7777777777",
        preferred_language="eng",
        is_active=True
    )
    db.add(admin)

    generate_doctors(db)
    
    db.commit()
    db.close()
    print("Database seeded successfully!")

if __name__ == '__main__':
    main()
"""

with open(file_path, "w", encoding="utf-8") as f:
    f.write(new_seed_content)
print("Updated seed_demo_data.py")
