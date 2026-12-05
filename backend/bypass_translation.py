import re

file_path = "app/services/ml_service.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Completely bypass LLM input translation to make it instant and rely strictly on the multilingual alias dictionary
bypass_code = """    def _translate_to_english(self, text: str, language: str) -> str:
        # Bypassed LLM translation due to hallucination on small models.
        # System now relies exclusively on deterministic multilingual dictionary matching.
        return text"""

content = re.sub(r'    def _translate_to_english.*?return text', bypass_code, content, flags=re.DOTALL)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated ml_service.py: Bypassed input translation successfully!")
