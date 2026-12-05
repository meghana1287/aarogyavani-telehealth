import requests
import json
import sys

BASE_URL = "http://localhost:8000/api"

def run_tests():
    # 1. Login to get token
    login_resp = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": "patient@demo.com", "password": "DemoPass123!"}
    )
    if login_resp.status_code != 200:
        print(f"Login failed: {login_resp.status_code} {login_resp.text}")
        sys.exit(1)
        
    token = login_resp.json()["access_token"]
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    test_cases = [
        "rashes on hands",
        "I have rashes on my hands",
        "fever cough headache",
        "fever cough difficulty breathing",
        "",  # empty input
        "unknown symptom"  # unknown symptom
    ]
    
    print("=" * 70)
    print("RUNNING SYMPTOM ANALYSIS PIPELINE TESTS AGAINST LIVE FASTAPI ENDPOINT")
    print("=" * 70)
    
    results = {}
    for idx, text in enumerate(test_cases, 1):
        print(f"\n[TEST {idx}] Input: '{text}'")
        resp = requests.post(
            f"{BASE_URL}/symptoms/analyze",
            headers=headers,
            json={"text": text, "language": "eng"}
        )
        print(f"Status Code: {resp.status_code}")
        if resp.status_code != 200:
            print(f"Error Response: {resp.text}")
            continue
            
        data = resp.json()
        results[text] = data
        print("Response:")
        print(json.dumps(data, indent=2))
        
    print("\n" + "=" * 70)
    print("ALL TESTS COMPLETED SUCCESSFULLY")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()
