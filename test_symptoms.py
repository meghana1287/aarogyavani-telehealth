import requests

def test_pipeline():
    base_url = "http://localhost:8001/api"
    
    # 1. Login to get token
    login_data = {
        "email": "admin@demo.com",
        "password": "DemoPass123!"
    }
    
    print("Logging in...")
    resp = requests.post(f"{base_url}/auth/login", json=login_data)
    if resp.status_code != 200:
        print("Login failed:", resp.text)
        return
        
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. Test English Input
    print("\n--- Test 1: English (Psoriasis) ---")
    data_en = {
        "text": "I have red patches on my skin with silvery scales, and my elbows are extremely itchy.",
        "language": "en-IN"
    }
    resp_en = requests.post(f"{base_url}/symptoms/analyze", json=data_en, headers=headers)
    print("Status:", resp_en.status_code)
    import json
    print(json.dumps(resp_en.json(), indent=2))
    
    # 3. Test Hindi Input (if gemini is configured, it will translate, else it falls back)
    print("\n--- Test 2: Hindi (Migraine) ---")
    data_hi = {
        "text": "मेरे सिर के एक तरफ बहुत तेज दर्द हो रहा है और मुझे उल्टी जैसा महसूस हो रहा है।",
        "language": "hi-IN"
    }
    resp_hi = requests.post(f"{base_url}/symptoms/analyze", json=data_hi, headers=headers)
    print("Status:", resp_hi.status_code)
    print(json.dumps(resp_hi.json(), indent=2))

    # 4. Test Emergency Override
    print("\n--- Test 3: Emergency (Heart Attack keywords) ---")
    data_em = {
        "text": "I have severe chest pain and left arm numbness.",
        "language": "en-IN"
    }
    resp_em = requests.post(f"{base_url}/symptoms/analyze", json=data_em, headers=headers)
    print("Status:", resp_em.status_code)
    print(json.dumps(resp_em.json(), indent=2))

if __name__ == "__main__":
    test_pipeline()
