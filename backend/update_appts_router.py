import re

file_path = "app/routers/appointments.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Update get_available_doctors definition
content = content.replace("def get_available_doctors(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):", "from typing import Optional\n\n@router.get(\"/doctors\", response_model=List[DoctorPublicProfile])\ndef get_available_doctors(specialization: Optional[str] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):")

# Update query logic
old_query = """    doctors = db.query(User).join(DoctorProfile).filter(
        User.role == "doctor",
        User.is_active == True,
        DoctorProfile.is_available == True
    ).all()"""

new_query = """    query = db.query(User).join(DoctorProfile).filter(
        User.role == "doctor",
        User.is_active == True,
        DoctorProfile.is_available == True
    )
    if specialization:
        query = query.filter(DoctorProfile.specialization.ilike(f"%{specialization}%"))
    doctors = query.all()"""

content = content.replace(old_query, new_query)

# Update DoctorPublicProfile instantiation
old_inst = """            experience_years=dp.experience_years,
            languages_spoken=dp.languages_spoken,
            consultation_fee=dp.consultation_fee,
            bio=dp.bio
        ))"""
new_inst = """            experience_years=dp.experience_years,
            languages_spoken=dp.languages_spoken,
            consultation_fee=dp.consultation_fee,
            bio=dp.bio,
            hospital_clinic=dp.hospital_clinic,
            city=dp.city,
            consultation_type=dp.consultation_type,
            available_days=dp.available_days,
            available_time_slots=dp.available_time_slots,
            rating=dp.rating
        ))"""

content = content.replace(old_inst, new_inst)

# Remove the duplicate @router.get since I accidentally prepended it
content = content.replace("@router.get(\"/doctors\", response_model=List[DoctorPublicProfile])\nfrom typing import Optional\n\n@router.get(\"/doctors\", response_model=List[DoctorPublicProfile])", "from typing import Optional\n\n@router.get(\"/doctors\", response_model=List[DoctorPublicProfile])")


with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated appointments.py router")
