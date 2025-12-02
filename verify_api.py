import requests
import json

try:
    response = requests.get("http://localhost:8000/api/portfolio")
    if response.status_code == 200:
        print("API Verification Successful!")
        data = response.json()
        print(json.dumps(data, indent=2))
    else:
        print(f"API Verification Failed: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"Connection Failed: {str(e)}")
