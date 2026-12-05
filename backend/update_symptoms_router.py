import re

file_path = "app/routers/symptoms.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

old_log_creation = """        log = SymptomAnalysisLog(
            patient_id=current_user.id,
            raw_symptoms=payload.text,
            language_code=payload.language,
            predicted_category=result["predicted_condition"],
            confidence_score=result["confidence"],
            is_emergency=(result["urgency"] == "emergency"),
            needs_clarification=result.get("needs_more_information", False),
            model_version=result["model_version"]
        )"""

new_log_creation = """        log = SymptomAnalysisLog(
            patient_id=current_user.id,
            raw_symptoms=payload.text,
            language_code=payload.language,
            normalized_symptoms=result.get("normalized_symptoms", []),
            predicted_category=result["predicted_condition"],
            confidence_score=result["confidence"],
            recommended_specialization=result.get("recommended_specialization"),
            urgency=result.get("urgency"),
            urgency_reason=result.get("urgency_reason"),
            is_emergency=(result.get("urgency") == "emergency"),
            needs_clarification=result.get("needs_more_information", False),
            model_version=result["model_version"]
        )"""

content = content.replace(old_log_creation, new_log_creation)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated symptoms.py router")
