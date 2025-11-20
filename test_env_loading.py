#!/usr/bin/env python3
"""Test script to verify .env loading and environment variables"""

import os
from dotenv import load_dotenv

def test_env_loading():
    print("🧪 Testing Environment Variable Loading")
    print("=" * 50)
    
    # Load .env file
    load_dotenv()
    
    # Test required variables
    env_vars = {
        'GROQ_API_KEY': os.getenv('GROQ_API_KEY'),
        'GROQ_MODEL': os.getenv('GROQ_MODEL'),
        'GROQ_URL': os.getenv('GROQ_URL'),
        'SERVER_HOST': os.getenv('SERVER_HOST'),
        'SERVER_PORT': os.getenv('SERVER_PORT'),
        'DEBUG_MODE': os.getenv('DEBUG_MODE'),
        'DEFAULT_THEME': os.getenv('DEFAULT_THEME')
    }
    
    print("📋 Environment Variables Status:")
    print("-" * 50)
    
    for var_name, var_value in env_vars.items():
        if var_value:
            if var_name == 'GROQ_API_KEY':
                # Mask the API key for security
                masked_value = var_value[:8] + '*' * (len(var_value) - 12) + var_value[-4:]
                print(f"✅ {var_name}: {masked_value}")
            else:
                print(f"✅ {var_name}: {var_value}")
        else:
            print(f"❌ {var_name}: NOT SET")
    
    print("\n🔍 Testing MindMorphAI Class:")
    print("-" * 50)
    
    try:
        # Test importing and initializing the AI class
        from mindmorph_server import MindMorphAI
        
        ai = MindMorphAI()
        print(f"✅ MindMorphAI initialized successfully")
        print(f"🤖 Model: {ai.groq_model}")
        print(f"🌐 URL: {ai.groq_url}")
        print(f"🔑 API Key: {ai.groq_api_key[:8]}...{ai.groq_api_key[-4:]}")
        
    except Exception as e:
        print(f"❌ Error initializing MindMorphAI: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Environment Configuration Test Complete!")

if __name__ == "__main__":
    test_env_loading()