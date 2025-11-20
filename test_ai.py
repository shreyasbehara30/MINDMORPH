"""
Comprehensive Test Script for MindMorph AI Model with Groq API
"""
import sys
import os
import json
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.append(os.path.dirname(__file__))

def test_ai_model():
    try:
        print("🤖 Initializing MindMorph AI with Groq API...")
        from model import MindMorphAI
        ai = MindMorphAI()
        print("✅ AI Model initialized successfully!")
        
        # Test messages covering different emotional states
        test_cases = [
            {
                "message": "I'm feeling really anxious about my presentation tomorrow and I can't sleep",
                "expected_emotion": "anxiety",
                "description": "Anxiety Test"
            },
            {
                "message": "I've been feeling really depressed lately and nothing seems to bring me joy anymore", 
                "expected_emotion": "sadness",
                "description": "Depression Test"
            },
            {
                "message": "I'm having the most amazing day! Everything is going perfectly and I feel so grateful",
                "expected_emotion": "joy", 
                "description": "Happiness Test"
            },
            {
                "message": "I'm completely overwhelmed with work deadlines and I don't know how to cope with all this pressure",
                "expected_emotion": "fear",
                "description": "Stress/Overwhelm Test"
            },
            {
                "message": "I'm so angry at my boss for treating me unfairly, I feel like screaming",
                "expected_emotion": "anger",
                "description": "Anger Test"
            },
            {
                "message": "I feel so lonely and isolated, like nobody understands me or cares about me",
                "expected_emotion": "sadness",
                "description": "Loneliness Test"
            }
        ]
        
        print(f"\n{'='*80}")
        print("🧪 TESTING MINDMORPH AI MODEL WITH GROQ API")
        print(f"{'='*80}")
        
        results = []
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n[TEST {i}/{len(test_cases)}] {test_case['description']}")
            print(f"📝 Input: {test_case['message']}")
            print("-" * 70)
            
            try:
                start_time = time.time()
                
                # Generate AI response
                result = ai.generate_response(test_case['message'])
                
                end_time = time.time()
                response_time = end_time - start_time
                
                # Display results
                print(f"🤖 AI Response: {result['response']}")
                print(f"😊 Detected Emotion: {result['emotion']['label']} (confidence: {result['emotion']['score']:.2f})")
                print(f"💭 Sentiment: {result['sentiment']['label']} (score: {result['sentiment']['score']:.2f})")
                print(f"🎯 Intent: {result['intent']}")
                print(f"🔧 Source: {result['source']}")
                print(f"⏱️ Response Time: {response_time:.2f} seconds")
                
                # Check if it's a real AI response
                if result['source'] == 'groq_api':
                    print("✅ SUCCESS: Real AI response generated!")
                    status = "✅ PASS"
                else:
                    print("⚠️ WARNING: Using fallback response")
                    status = "⚠️ FALLBACK"
                
                results.append({
                    "test": test_case['description'],
                    "status": status,
                    "emotion_detected": result['emotion']['label'],
                    "response_time": response_time,
                    "source": result['source']
                })
                
            except Exception as e:
                print(f"❌ ERROR: {e}")
                results.append({
                    "test": test_case['description'],
                    "status": "❌ FAILED",
                    "error": str(e)
                })
            
            print()
        
        # Test conversation history
        print(f"\n{'='*80}")
        print("🔄 TESTING CONVERSATION CONTEXT")
        print(f"{'='*80}")
        
        conversation_history = [
            "I've been feeling really down lately",
            "Everything just seems pointless and I have no energy"
        ]
        
        context_message = "Can you help me feel better?"
        
        print(f"📚 Conversation History: {conversation_history}")
        print(f"📝 Current Message: {context_message}")
        print("-" * 70)
        
        try:
            context_result = ai.generate_response(context_message, conversation_history)
            print(f"🤖 Context-Aware Response: {context_result['response']}")
            print(f"🔧 Source: {context_result['source']}")
            
            if len(context_result['response']) > 50:
                print("✅ SUCCESS: Generated contextual response!")
            else:
                print("⚠️ WARNING: Response seems too short")
                
        except Exception as e:
            print(f"❌ Context Test ERROR: {e}")
        
        # Display summary
        print(f"\n{'='*80}")
        print("📊 TEST SUMMARY")
        print(f"{'='*80}")
        
        passed = sum(1 for r in results if "PASS" in r['status'])
        total = len(results)
        
        print(f"🎯 Tests Passed: {passed}/{total}")
        print(f"🚀 Groq API Integration: {'✅ Working' if any(r.get('source') == 'groq_api' for r in results) else '❌ Failed'}")
        print(f"🧠 Emotion Detection: {'✅ Working' if any('emotion_detected' in r for r in results) else '❌ Failed'}")
        
        avg_response_time = sum(r.get('response_time', 0) for r in results if 'response_time' in r) / len([r for r in results if 'response_time' in r])
        print(f"⚡ Average Response Time: {avg_response_time:.2f} seconds")
        
        if passed == total:
            print(f"\n🎉 ALL TESTS PASSED! Your MindMorph AI is ready to use!")
            print(f"🌐 Start the server with: python model.py")
        else:
            print(f"\n⚠️ Some tests failed. Check the API key and internet connection.")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("📦 Please install required packages:")
        print("   pip install torch transformers flask flask-cors requests")
        return False
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        print("🔍 Please check your Python environment and dependencies")
        return False

def test_api_directly():
    """Test Groq API directly without loading heavy models"""
    print("\n🔍 Testing Groq API connection directly...")
    
    import requests
    
    headers = {
        "Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say hello and confirm you're working!"}
        ],
        "max_tokens": 50
    }
    
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            api_response = result["choices"][0]["message"]["content"]
            print(f"✅ Groq API Response: {api_response}")
            return True
        else:
            print(f"❌ API Error {response.status_code}: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ API Connection Error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting MindMorph AI Comprehensive Test Suite...")
    
    # Test API connection first
    api_works = test_api_directly()
    
    if api_works:
        print("✅ Groq API connection successful! Proceeding with full tests...\n")
        test_ai_model()
    else:
        print("❌ Groq API connection failed! Please check your API key and internet connection.")
        api_key = os.getenv('GROQ_API_KEY')
        masked_key = api_key[:8] + '*' * (len(api_key) - 12) + api_key[-4:] if api_key else 'NOT SET'
        print(f"🔑 Current API Key: {masked_key}")
