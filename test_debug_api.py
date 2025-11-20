#!/usr/bin/env python3
"""Test script to send a chat message and monitor the debug output"""

import requests
import json
import time

def test_chat_api():
    url = "http://127.0.0.1:5000/chat"
    
    test_data = {
        "message": "Hello, I'm feeling anxious about my work",
        "user_id": "test_user_123"
    }
    
    print("🧪 Testing Chat API with Groq Integration")
    print(f"📨 Sending message: {test_data['message']}")
    print("⏳ Waiting for response...")
    
    try:
        response = requests.post(url, 
                               json=test_data, 
                               headers={'Content-Type': 'application/json'},
                               timeout=30)
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Response received:")
            print(json.dumps(result, indent=2))
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.Timeout:
        print("⏰ Request timed out after 30 seconds")
    except requests.exceptions.ConnectionError:
        print("🔌 Could not connect to server")
    except Exception as e:
        print(f"💥 Unexpected error: {e}")

if __name__ == "__main__":
    test_chat_api()