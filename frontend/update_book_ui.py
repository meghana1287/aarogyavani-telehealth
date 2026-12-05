import re

file_path = "src/pages/DoctorRecommendation.jsx"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

old_block = """        await bookAppointment({
          doctor_id: parseInt(bookingForm.doctorId),
          appointment_time: appointmentTime,
          reason: bookingForm.reason,
          symptoms_summary: mlData?.originalInput || null,
          predicted_condition: mlData?.conditions[0]?.name || null,
          // symptom_analysis_id could be added if we returned it from the API
        });"""

new_block = """        await bookAppointment({
          doctor_id: parseInt(bookingForm.doctorId),
          appointment_time: appointmentTime,
          reason: bookingForm.reason,
          symptoms_summary: mlData?.originalInput || null,
          predicted_condition: mlData?.conditions[0]?.name || null,
          symptom_analysis_id: mlData?.logId || null
        });"""

content = content.replace(old_block, new_block)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated DoctorRecommendation.jsx handleBook")
