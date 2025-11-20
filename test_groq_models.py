"""
Check available Groq models
"""
import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_groq_models():
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        print("❌ GROQ_API_KEY environment variable not set")
        return
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Test with different model names
    models_to_test = [
        "llama-3.1-70b-versatile",
        "llama-3.1-8b-instant", 
        "mixtral-8x7b-32768",
        "gemma-7b-it",
        "llama3-groq-70b-8192-tool-use-preview",
        "llama3-groq-8b-8192-tool-use-preview"
    ]
    
    for model in models_to_test:
        print(f"Testing model: {model}")
        
        data = {
            "model": model,
            "messages": [
                {"role": "user", "content": "Hello"}
            ],
            "max_tokens": 10
        }
        
        try:
            response = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ {model} - WORKS!")
                result = response.json()
                print(f"   Response: {result['choices'][0]['message']['content']}")
                return model  # Return the first working model
            else:
                print(f"❌ {model} - Error {response.status_code}")
                
        except Exception as e:
            print(f"❌ {model} - Exception: {e}")
    
    return None

if __name__ == "__main__":
    working_model = check_groq_models()
    if working_model:
        print(f"\n🎉 Use this model in your code: {working_model}")
    else:
        print("\n❌ No working models found!")
