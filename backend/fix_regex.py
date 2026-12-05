import re

file_path = "app/services/ml_service.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

old_match = re.search(r'    def _extract_via_aliases.*?return detected', content, flags=re.DOTALL)
if old_match:
    old_code = old_match.group(0)
    new_code = """    def _extract_via_aliases(self, text: str) -> set:
        \"\"\"Match natural language text against the comprehensive alias dictionary.\"\"\"
        detected = set()
        clean = text.lower()
        clean = re.sub(r'[,.!?/:;"\(\)]', ' ', clean)
        clean = re.sub(r'\s+', ' ', clean).strip()

        # Build (alias, canonical) pairs sorted longest-first for greedy match
        pairs = []
        for canonical, aliases in SYMPTOM_ALIASES.items():
            for alias in aliases:
                pairs.append((alias.lower(), canonical))
        pairs.sort(key=lambda x: len(x[0]), reverse=True)

        for alias, canonical in pairs:
            if alias in clean:
                detected.add(canonical)
                clean = clean.replace(alias, " ")
        
        return detected"""
    
    content = content.replace(old_code, new_code)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("Fixed!")
else:
    print("Could not find the function block.")
