import re

file_path = "app/schemas/appointment.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

new_fields = """    consultation_fee: float
    bio: Optional[str] = None
    hospital_clinic: Optional[str] = None
    city: Optional[str] = None
    consultation_type: str = "online"
    available_days: List[str] = []
    available_time_slots: List[str] = []
    rating: float = 4.5"""

content = content.replace("    consultation_fee: float\n    bio: Optional[str] = None", new_fields)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated appointment.py schema")
