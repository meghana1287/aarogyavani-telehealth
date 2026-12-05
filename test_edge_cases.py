import requests
import time

BASE_URL = "http://127.0.0.1:8001/api"

def run_tests():
    print("--- Running Test 5: Error Handling ---")
    
    # 1. Invalid login
    r = requests.post(f"{BASE_URL}/auth/login", json={"email": "fake@demo.com", "password": "wrong"})
    assert r.status_code == 401, f"Expected 401, got {r.status_code}"
    print("✅ Invalid login handled correctly (401)")

    # 2. Missing form fields
    r = requests.post(f"{BASE_URL}/auth/login", json={"email": "fake@demo.com"}) # Missing password
    assert r.status_code == 422, f"Expected 422, got {r.status_code}"
    print("✅ Missing form fields handled correctly (422)")

    # 3. Invalid API request (wrong method)
    r = requests.get(f"{BASE_URL}/auth/login") 
    assert r.status_code == 405, f"Expected 405, got {r.status_code}"
    print("✅ Invalid API request handled correctly (405)")

    # 4. Unauthorized access (No token)
    r = requests.get(f"{BASE_URL}/dashboard/patient")
    assert r.status_code == 401, f"Expected 401, got {r.status_code}"
    print("✅ Unauthorized access handled correctly (401)")

    # 5. Unsupported language
    r = requests.post(f"{BASE_URL}/symptoms/analyze", json={"text": "hello", "language": "fr"})
    # It might fallback to English or throw 400. Let's see what it does.
    # Actually Pydantic restricts it to en, te, hi. So it should be 422.
    assert r.status_code in [400, 422], f"Expected 400 or 422, got {r.status_code}"
    print("✅ Unsupported language handled correctly (422 Pydantic Validation)")
    
    print("--- All API Error Tests Passed ---")

if __name__ == "__main__":
    run_tests()
