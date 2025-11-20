#!/usr/bin/env python3
"""
Simple AI Server - Minimal working version for testing connection
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy", 
        "message": "AI server is running",
        "timestamp": "2025-09-18T00:00:00"
    })

@app.route('/chat', methods=['POST'])
def chat():
    """Simple chat endpoint"""
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        # Simple responses for testing
        responses = [
            "I'm here to listen and support you. How are you feeling today?",
            "Thank you for sharing that with me. Can you tell me more about what's on your mind?",
            "I understand this might be difficult to talk about. You're doing great by reaching out.",
            "Your feelings are valid. What would help you feel better right now?",
            "I'm glad you're talking to me about this. How has your day been overall?"
        ]
        
        # Simple response selection based on message content
        response = responses[len(user_message) % len(responses)]
        
        logger.info(f"Received message: {user_message[:50]}...")
        
        return jsonify({
            "response": response,
            "sentiment": "neutral",
            "emotion": "calm",
            "status": "success"
        })
        
    except Exception as e:
        logger.error(f"Chat error: {e}")
        return jsonify({"error": "Chat processing failed"}), 500

@app.route('/tasks', methods=['POST'])
def create_task():
    """Simple task creation endpoint"""
    try:
        data = request.get_json()
        task_description = data.get('description', 'New task')
        
        return jsonify({
            "task_id": 1,
            "description": task_description,
            "status": "pending",
            "created": "2025-09-18T00:00:00"
        })
        
    except Exception as e:
        logger.error(f"Task creation error: {e}")
        return jsonify({"error": "Task creation failed"}), 500

if __name__ == '__main__':
    print("🚀 Starting MindMorph AI Simple Server...")
    print("   Server: http://127.0.0.1:5000")
    print("   Health: http://127.0.0.1:5000/health")
    print("   Ready to help!")
    
    try:
        app.run(
            host='127.0.0.1',
            port=5000,
            debug=False,
            threaded=True,
            use_reloader=False
        )
    except Exception as e:
        print(f"❌ Server error: {e}")
        input("Press Enter to exit...")