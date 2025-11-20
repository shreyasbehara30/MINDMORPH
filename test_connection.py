#!/usr/bin/env python3

import requests
import json
import time

def test_ai_connection():
    """Test connection to the AI server"""
    server_url = "http://localhost:5000"
    
    print("Testing AI Server Connection...")
    print(f"Server URL: {server_url}")
    
    try:
        # Test the health endpoint
        health_response = requests.get(f"{server_url}/health", timeout=5)
        if health_response.status_code == 200:
            print("✅ Health check passed")
            health_data = health_response.json()
            print(f"   Status: {health_data.get('status', 'Unknown')}")
            print(f"   Timestamp: {health_data.get('timestamp', 'Unknown')}")
        else:
            print(f"❌ Health check failed: {health_response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Health check failed: {e}")
        return False
    
    try:
        # Test a simple chat message
        test_message = {
            "message": "Hello, are you working?",
            "user_id": "test_user"
        }
        
        print("\nTesting chat functionality...")
        chat_response = requests.post(
            f"{server_url}/chat", 
            json=test_message,
            timeout=30
        )
        
        if chat_response.status_code == 200:
            response_data = chat_response.json()
            print("✅ Chat test passed")
            print(f"   Response: {response_data.get('response', 'No response')[:100]}...")
            return True
        else:
            print(f"❌ Chat test failed: {chat_response.status_code}")
            print(f"   Error: {chat_response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Chat test failed: {e}")
        return False

def main():
    print("=== AI Server Connection Test ===")
    
    # Wait a moment for server to fully start
    print("Waiting 2 seconds for server to initialize...")
    time.sleep(2)
    
    success = test_ai_connection()
    
    if success:
        print("\n🎉 All tests passed! AI server is running and responsive.")
    else:
        print("\n💥 Connection test failed. Please check the AI server.")
        
    return success

if __name__ == "__main__":
    main()
