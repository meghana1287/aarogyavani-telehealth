import requests

def test_chat():
    try:
        # First login to get a token
        login_resp = requests.post("http://localhost:8001/api/auth/login", json={
            "email": "testpatient99@example.com",
            "password": "Password123!"
        })
        if login_resp.status_code != 200:
            print(f"Login failed: {login_resp.text}")
            return
            
        token = login_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        chat_resp = requests.post("http://localhost:8001/api/chat/", json={
            "message": "Hello",
            "language": "English"
        }, headers=headers)
        
        print(f"Chat Response Code: {chat_resp.status_code}")
        print(f"Chat Response Body: {chat_resp.text}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_chat()
