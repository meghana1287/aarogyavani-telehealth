import json
import re

transcript_path = r"C:\Users\jagad\.gemini\antigravity\brain\5afb6771-7026-4b87-a188-b1af328315a7\.system_generated\logs\transcript_full.jsonl"

last_user_message = ""
with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        try:
            data = json.loads(line)
            if data.get('type') == 'USER_INPUT':
                last_user_message = data.get('content', '')
        except:
            pass

# Extract the CSV part
if "Patient_ID,Age,Gender,Symptoms,Symptom_Count,Disease" in last_user_message:
    csv_data = last_user_message.split("</ADDITIONAL_METADATA>")[-1].strip()
    with open(r"c:\Users\jagad\OneDrive\Desktop\project\backend\data\custom_dataset.csv", 'w', encoding='utf-8') as f:
        f.write(csv_data)
    print("Dataset extracted and saved to backend/data/custom_dataset.csv!")
else:
    print("Dataset header not found in the last user message.")
