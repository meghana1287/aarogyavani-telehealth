import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

login = requests.post('http://localhost:8000/api/auth/login',
                       json={'email': 'patient@demo.com', 'password': 'DemoPass123!'})
token = login.json().get('access_token')
headers = {'Authorization': f'Bearer {token}'}

tests = [
    # Previously fixed edge cases
    ('burning sensation when urinating and dark urine', 'eng'),
    ('my skin is yellow and my eyes are yellow', 'eng'),
    # Wide coverage tests
    ('rashes on hands', 'eng'),
    ('I have joint pain and muscle weakness', 'eng'),
    ('stomach pain and vomiting', 'eng'),
    ('I feel dizzy and have blurred vision', 'eng'),
    ('I have acne and blackheads', 'eng'),
    ('diarrhea and dehydration', 'eng'),
    ('sore throat and sneezing', 'eng'),
    ('blood in stool and pain in anal region', 'eng'),
    ('peeling skin and silver scales', 'eng'),
    ('I have a swollen thyroid', 'eng'),
    ('depression and lack of concentration', 'eng'),
    ('I have irregular periods', 'eng'),
    ('chest pain and difficulty breathing', 'eng'),
    ('I have cold hands and feet', 'eng'),
    ('swollen lymph nodes and fatigue', 'eng'),
    ('loss of appetite and nausea', 'eng'),
    ('I have brittle nails', 'eng'),
    ('runny nose and watery eyes', 'eng'),
    ('excessive hunger and frequent urination', 'eng'),
    ('I am confused and have slurred speech', 'eng'),
    ('puffy face and swollen extremities', 'eng'),
    ('itching and nodules on skin', 'eng'),
    ('stiff neck and spinning sensation', 'eng'),
]

print(f"{'#':<3} {'Input':<52} {'Symptoms Found':<48} {'Prediction':<35} {'Conf':>5} {'Urgency':<20}")
print("-" * 165)

for i, (text, lang) in enumerate(tests, 1):
    r = requests.post('http://localhost:8000/api/symptoms/analyze',
                       json={'text': text, 'language': lang}, headers=headers)
    d = r.json()
    syms = ', '.join(d.get('normalized_symptoms', []))
    print(f"{i:<3} {text:<52} {syms:<48} {d.get('predicted_condition',''):<35} {d.get('confidence',0):>5.2f} {d.get('urgency',''):<20}")

print(f"\n{'='*80}")
print("FULL JSON: 'my skin is yellow and my eyes are yellow'")
print('='*80)
r = requests.post('http://localhost:8000/api/symptoms/analyze',
                   json={'text': 'my skin is yellow and my eyes are yellow', 'language': 'eng'}, headers=headers)
print(json.dumps(r.json(), indent=2))

print(f"\n{'='*80}")
print("FULL JSON: 'chest pain and difficulty breathing'")
print('='*80)
r = requests.post('http://localhost:8000/api/symptoms/analyze',
                   json={'text': 'chest pain and difficulty breathing', 'language': 'eng'}, headers=headers)
print(json.dumps(r.json(), indent=2))
