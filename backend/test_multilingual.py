import requests
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

# Login to get token
login = requests.post('http://localhost:8000/api/auth/login',
                      json={'email': 'patient@demo.com', 'password': 'DemoPass123!'})
token = login.json().get('access_token')
headers = {'Authorization': f'Bearer {token}'}

tests = [
    # Telugu
    ("చెయ్యి మీద బుగ్గలు", "te-IN"), # "bubbles/rashes on hand"
    ("జ్వరం", "te-IN"), # "I have a fever and cough"
    # Hindi
    ("मुझे बुखार और खांसी है", "hi-IN"), # "I have fever and cough"
    # English (should pass through without translation overhead)
    ("I have fever and cough", "eng")
]

for text, lang in tests:
    print(f"\n--- Testing: '{text}' ({lang}) ---")
    r = requests.post('http://localhost:8000/api/symptoms/analyze',
                      json={'text': text, 'language': lang}, headers=headers)
    
    if r.status_code == 200:
        d = r.json()
        print(f"Success: {d.get('success')}")
        print(f"Extracted Symptoms: {d.get('normalized_symptoms')}")
        print(f"Predicted Condition: {d.get('predicted_condition')}")
        print(f"Recommended Specialist: {d.get('recommended_specialization')}")
        print(f"Guidance: {d.get('guidance')}")
    else:
        print(f"Error {r.status_code}: {r.text}")
