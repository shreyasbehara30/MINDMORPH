#!/usr/bin/env python3
"""
Simple MindMorph AI Server Startup
Direct startup without debug mode to avoid restart issues
"""

import os
import sys

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

if __name__ == "__main__":
    print("🧠 Starting MindMorph AI Server (Production Mode)...")
    print("📡 Server will be available at: http://localhost:5000")
    print("🔧 Loading AI models... (this may take a moment)")
    
    try:
        # Import and run the Flask app
        from model import app, ai_model
        
        print("✅ AI models loaded successfully!")
        print("🚀 Starting server...")
        
        # Run without debug mode to prevent restart issues
        app.run(debug=False, host='localhost', port=5000, threaded=True)
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Make sure all dependencies are installed:")
        print("   pip install torch transformers flask flask-cors requests")
        
    except Exception as e:
        print(f"❌ Server error: {e}")
        
    input("Press Enter to exit...")