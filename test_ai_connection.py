"""
Test script for MindMorph AI Server
"""
import requests
import json

def test_ai_server():
    """Test the AI server endpoints"""
    base_url = "http://localhost:5000"
    
    print("🧪 Testing MindMorph AI Server...")
    print("=" * 50)
    
    # Test 1: Health check
    try:
        response = requests.get(f"{base_url}/health")
        print(f"✅ Health Check: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"❌ Health Check Failed: {e}")
    
    print("-" * 30)
    
    # Test 2: Chat endpoint
    try:
        chat_data = {
            "message": "I'm feeling anxious about my upcoming exam",
            "user_id": "test_user",
            "session_id": "test_session"
        }
        
        response = requests.post(f"{base_url}/chat", json=chat_data)
        print(f"✅ Chat Test: {response.status_code}")
        result = response.json()
        print(f"   AI Response: {result.get('response', 'No response')}")
        print(f"   Sentiment: {result.get('sentiment', 'No sentiment')}")
        print(f"   Confidence: {result.get('confidence', 'No confidence')}")
    except Exception as e:
        print(f"❌ Chat Test Failed: {e}")
    
    print("-" * 30)
    
    # Test 3: Sentiment analysis
    try:
        sentiment_data = {
            "text": "I had a wonderful day today! Everything went perfectly."
        }
        
        response = requests.post(f"{base_url}/analyze", json=sentiment_data)
        print(f"✅ Sentiment Analysis: {response.status_code}")
        result = response.json()
        print(f"   Sentiment: {result.get('sentiment', 'No sentiment')}")
        print(f"   Score: {result.get('score', 'No score')}")
    except Exception as e:
        print(f"❌ Sentiment Analysis Failed: {e}")

if __name__ == "__main__":
    test_ai_server()