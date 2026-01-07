import requests
import sys

BASE_URL = "http://localhost:8000"

def test_backend():
    print(f"Testing Backend at {BASE_URL}")
    
    # 1. Create Session
    try:
        print("1. Creating Session...")
        res = requests.post(f"{BASE_URL}/session/new")
        print(f"Status: {res.status_code}")
        if res.status_code != 200:
            print(f"Error: {res.text}")
            return
            
        data = res.json()
        session_id = data.get("session_id")
        print(f"Session ID: {session_id}")
    except Exception as e:
        print(f"Failed to connect: {e}")
        return

    # 2. Send Message
    try:
        print("\n2. Sending Message (Chat)...")
        payload = {
            "session_id": session_id,
            "message": "Olá, eu sou um guerreiro."
        }
        res = requests.post(f"{BASE_URL}/chat", json=payload)
        print(f"Status: {res.status_code}")
        print(f"Response Body: {res.text}")
    except Exception as e:
        print(f"Failed to chat: {e}")

if __name__ == "__main__":
    test_backend()
