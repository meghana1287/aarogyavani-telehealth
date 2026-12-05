import os

file_path = "src/services/api.js"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

new_api = """
export async function getClinicalSummary(appointmentId) {
  const response = await api.get(`/appointments/${appointmentId}/clinical-summary`);
  return response.data;
}
"""

content += new_api

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated frontend api.js")
