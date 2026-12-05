import re

file_path = "src/pages/SymptomAnalysis.jsx"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

old_block = """          recommendedSpecialization: resp.recommended_specialization,
          needsMoreInformation: resp.needs_more_information"""

new_block = """          recommendedSpecialization: resp.recommended_specialization,
          needsMoreInformation: resp.needs_more_information,
          originalInput: resp.original_input || transcript,
          logId: resp.log_id || null"""

content = content.replace(old_block, new_block)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated SymptomAnalysis.jsx")
