#!/usr/bin/env python3
"""Standalone test to verify the Groq API integration is working"""

import json
import time

# Test data
test_message = "Hello, I'm feeling anxious about work today. Can you help me?"
test_data = {
    "message": test_message,
    "user_id": "debug_test_123"
}

print("🧪 DIRECT AI TEST")
print("=" * 50)
print(f"📝 Test Message: {test_message}")
print("⏳ Processing...")

# Import and test the AI class directly
try:
    from mindmorph_server_enhanced import MindMorphAI
    
    ai = MindMorphAI()
    result = ai.get_ai_response(test_message, "debug_test_123")
    
    print("\n✅ RESULTS:")
    print("=" * 50)
    print(f"📤 Response: {result['response']}")
    print(f"😊 Sentiment: {result['sentiment']}")
    print(f"💭 Emotion: {result['emotion']}")
    print(f"📊 Status: {result['status']}")
    
    if result['status'] == 'success':
        print("\n🎉 SUCCESS: Groq API is working and generating NLP responses!")
    else:
        print(f"\n⚠️  FALLBACK: Using fallback response due to: {result['status']}")
        
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 50)