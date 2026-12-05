import os

file_path = "app/services/ml_service.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

old_block = """    def predict(self, text: str, language: str = "eng") -> Dict[str, Any]:
        original_input = text.strip() if text else ""

        # 0. Translate non-English input to English if needed
        english_input = self._translate_to_english(original_input, language)

        # 1. Symptom Extraction & Normalization
        detected_symptoms = self.normalize_and_extract_symptoms(english_input)"""

new_block = """    def predict(self, text: str, language: str = "eng") -> Dict[str, Any]:
        original_input = text.strip() if text else ""

        # 1. Extract directly from original input first (covers regional aliases)
        detected_symptoms = set(self.normalize_and_extract_symptoms(original_input))

        # 2. If non-English, also try English translation
        if language and language.lower() not in ["eng", "en"]:
            english_input = self._translate_to_english(original_input, language)
            if english_input and english_input != original_input:
                detected_symptoms.update(self.normalize_and_extract_symptoms(english_input))

        detected_symptoms = sorted(list(detected_symptoms))"""

content = content.replace(old_block, new_block)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Fixed extraction order in ml_service.py")
