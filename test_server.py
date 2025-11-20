import requests
import json
import time

def test_ai_server():
    base_url = "http://localhost:5000"
    
    print("🧪 Testing MindMorph AI Server...")
    
    # Test 1: Health Check
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check: PASSED")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check: FAILED (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Health check: FAILED (Error: {e})")
        return False
    
    # Test 2: Chat Endpoint
    try:
        chat_data = {
            "message": "Hello, how are you?",
            "user_id": "test_user"
        }
        response = requests.post(f"{base_url}/chat", 
                               json=chat_data, 
                               headers={"Content-Type": "application/json"},
                               timeout=10)
        
        if response.status_code == 200:
            print("✅ Chat endpoint: PASSED")
            result = response.json()
            print(f"   AI Response: {result.get('response', 'No response')}")
        else:
            print(f"❌ Chat endpoint: FAILED (Status: {response.status_code})")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Chat endpoint: FAILED (Error: {e})")
    
    # Test 3: Sentiment Analysis
    try:
        sentiment_data = {
            "text": "I'm feeling great today!"
        }
        response = requests.post(f"{base_url}/analyze", 
                               json=sentiment_data,
                               headers={"Content-Type": "application/json"},
                               timeout=10)
        
        if response.status_code == 200:
            print("✅ Sentiment analysis: PASSED")
            result = response.json()
            print(f"   Sentiment: {result.get('sentiment', 'Unknown')}")
            print(f"   Score: {result.get('score', 'N/A')}")
        else:
            print(f"❌ Sentiment analysis: FAILED (Status: {response.status_code})")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Sentiment analysis: FAILED (Error: {e})")
    
    print("\n🎯 Server testing complete!")
    return True

if __name__ == "__main__":
    test_ai_server()