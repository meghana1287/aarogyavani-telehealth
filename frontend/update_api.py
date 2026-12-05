import re

file_path = "src/services/api.js"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

content = content.replace(
    "export async function getAvailableDoctors() {\n  const response = await api.get(\"/appointments/doctors\");",
    "export async function getAvailableDoctors(specialization = \"\") {\n  const response = await api.get(`/appointments/doctors${specialization ? '?specialization=' + encodeURIComponent(specialization) : ''}`);"
)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated frontend api.js")
