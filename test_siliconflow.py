import requests
import json

API_KEY = "sk-vmromespafhyjxcdconeojpjqxxplvynhnfrebdttpizrgkb"
# Try standard OpenAI-compatible endpoint for SiliconFlow
URL = "https://api.siliconflow.com/v1/images/generations"

def test_gen():
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "black-forest-labs/FLUX.1-schnell",
        "prompt": "A detailed D&D fantasy map of a dark forest with ancient ruins, top-down view, parchment texture",
        "image_size": "1024x1024"
    }
    
    print(f"Sending request to {URL}...")
    try:
        resp = requests.post(URL, json=data, headers=headers, timeout=30)
        print(f"Status Code: {resp.status_code}")
        if resp.status_code == 200:
            result = resp.json()
            print("Success Response:", json.dumps(result, indent=2))
        else:
            print("Error Response:", resp.text)
            
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    test_gen()
