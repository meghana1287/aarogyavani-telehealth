import re

file_path = "app/services/ml_service.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Replace the "Insufficient Symptoms" check to also catch single generic symptoms
new_check = """        # 3. Check for Insufficient Information
        generic_symptoms = {"high_fever", "mild_fever", "headache", "vomiting", "fatigue", "nausea", "dizziness", "cough", "itching", "joint_pain", "stomach_pain"}
        
        is_insufficient = False
        if not detected_symptoms:
            is_insufficient = True
        elif len(detected_symptoms) == 1 and detected_symptoms[0] in generic_symptoms:
            is_insufficient = True
            
        if is_insufficient:
            cond, spec, guid = self._translate_response(
                "Insufficient Symptoms",
                "General Physician",
                "Please describe your symptoms with more detail (for example: rash, fever, cough, headache, itching, joint pain, vomiting, dizziness, chest pain) so our clinical model can analyze them.",
                language
            )
            return {
                "success": True,
                "original_input": original_input,
                "normalized_symptoms": detected_symptoms,
                "predicted_condition": cond,
                "confidence": 0.0,
                "recommended_specialization": spec,
                "urgency": urgency_level,
                "urgency_reason": urgency_reason,
                "needs_more_information": True,
                "model_version": self.model_version,
                "disclaimer": DISCLAIMER_TEXT,
                "guidance": guid,
                "is_emergency": (urgency_level == "emergency")
            }"""

content = re.sub(r'        # 3\. Check for Insufficient Information\s*if not detected_symptoms:.*?                "is_emergency": False\s*\}', new_check, content, flags=re.DOTALL)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated ml_service.py to block single generic symptoms like fever -> AIDS.")
