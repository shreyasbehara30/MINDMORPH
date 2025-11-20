#!/usr/bin/env python3
"""Simplified test server to debug the connection issue"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    try:
        with open('chat.html', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "Chat interface not found", 404

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "server": "MindMorph AI Test",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({"error": "Message is required"}), 400
        
        user_message = data.get('message', '')
        user_id = data.get('user_id', 'anonymous')
        
        logging.info(f"🔍 Received message from {user_id}: {user_message}")
        
        # Simple test response - no Groq API
        response = {
            "response": f"I understand you said: '{user_message}'. This is a test response to verify the connection is working properly.",
            "sentiment": "supportive",
            "emotion": "understanding",
            "status": "test_response"
        }
        
        logging.info(f"✅ Sending test response: {response['response'][:50]}...")
        return jsonify(response)
        
    except Exception as e:
        logging.error(f"❌ Chat error: {e}")
        return jsonify({
            "error": "Chat processing failed",
            "response": "I'm here to help. How are you feeling?",
            "status": "error"
        }), 500

if __name__ == '__main__':
    print("🧪 MindMorph AI Test Server")
    print(f"🌐 http://127.0.0.1:5000")
    print(f"🔍 Testing connection without Groq API")
    
    try:
        app.run(host='127.0.0.1', port=5000, debug=False, threaded=True, use_reloader=False)
    except Exception as e:
        print(f"❌ Error: {e}")
    print("Server stopped.")