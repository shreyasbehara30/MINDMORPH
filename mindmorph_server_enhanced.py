#!/usr/bin/env python3
"""
MindMorph AI - Production Server with Enhanced Error Handling
"""

import os
import sys
import json
import requests
import time
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__, static_folder='.')
CORS(app, origins=["*"])

class MindMorphAI:
    def __init__(self):
        # Load configuration from environment variables
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        self.groq_url = os.getenv('GROQ_URL', 'https://api.groq.com/openai/v1/chat/completions')
        self.groq_model = os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')
        
        # Validate required environment variables
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable is required but not set")
        
        logger.info("MindMorph AI initialized with environment variables")
        logger.info(f"Using Groq model: {self.groq_model}")

    def get_ai_response(self, user_message, user_id="anonymous"):
        """Generate AI response with comprehensive error handling"""
        logger.info(f"🔍 Processing message from {user_id}: {user_message[:50]}...")
        
        # Crisis detection
        crisis_keywords = ['suicide', 'kill myself', 'end it all', 'want to die', 'better off dead']
        if any(keyword in user_message.lower() for keyword in crisis_keywords):
            logger.warning(f"🚨 Crisis detected for user {user_id}")
            return {
                "response": "I'm really concerned about you. Please reach out to a mental health professional or crisis helpline immediately. In the US, call 988. Your life has value and there are people who want to help.",
                "sentiment": "crisis",
                "emotion": "concerned",
                "status": "crisis_response"
            }
        
        try:
            logger.info(f"🔄 Making Groq API request...")
            
            headers = {
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.groq_model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a compassionate mental health AI assistant. Provide supportive, empathetic responses to help users with their emotional wellbeing. Keep responses concise and caring."
                    },
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],
                "max_tokens": 500,
                "temperature": 0.7
            }
            
            logger.info(f"📡 Sending request to Groq API...")
            response = requests.post(
                self.groq_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            logger.info(f"📊 Groq API response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content']
                logger.info(f"✅ Groq API success: {ai_response[:50]}...")
                
                return {
                    "response": ai_response,
                    "sentiment": "supportive",
                    "emotion": "caring", 
                    "status": "success"
                }
            else:
                logger.error(f"❌ Groq API error: {response.status_code} - {response.text}")
                # Fall back to a supportive response
                return {
                    "response": f"I'm here to support you. How are you feeling about what's on your mind today? (API temporarily unavailable: {response.status_code})",
                    "sentiment": "supportive",
                    "emotion": "caring",
                    "status": "api_error_fallback"
                }
                
        except requests.exceptions.Timeout:
            logger.error("⏰ Groq API request timed out")
            return {
                "response": "I'm here to listen and support you. Sometimes my responses take a moment to process. What's weighing on your mind?",
                "sentiment": "supportive",
                "emotion": "patient",
                "status": "timeout_fallback"
            }
        except requests.exceptions.ConnectionError:
            logger.error("🔌 Cannot connect to Groq API")
            return {
                "response": "I'm experiencing some connection difficulties, but I want you to know that I'm here for you. What would you like to talk about?",
                "sentiment": "supportive",
                "emotion": "caring",
                "status": "connection_error_fallback"
            }
        except Exception as e:
            logger.error(f"💥 Unexpected error in get_ai_response: {str(e)}")
            
            # Check for crisis situation again in fallback
            if any(keyword in user_message.lower() for keyword in ['suicide', 'kill myself', 'end it all', 'want to die']):
                return {
                    "response": "I'm really concerned about you. Please reach out to a mental health professional or crisis helpline immediately. In the US, call 988. Your life has value and there are people who want to help.",
                    "sentiment": "crisis",
                    "emotion": "concerned",
                    "status": "crisis_response"
                }
            
            return {
                "response": f"I'm experiencing some technical difficulties with my AI system right now, but I'm still here to support you. How are you feeling today? What's on your mind?",
                "sentiment": "supportive", 
                "emotion": "caring",
                "status": "fallback"
            }

# Initialize AI
ai = MindMorphAI()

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
        "server": "MindMorph AI",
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
        
        result = ai.get_ai_response(user_message, user_id)
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"❌ Chat endpoint error: {str(e)}")
        return jsonify({
            "error": "Chat processing failed",
            "response": "I'm here to help. How are you feeling?",
            "status": "error"
        }), 500

@app.route('/tasks', methods=['POST'])
def create_task():
    try:
        data = request.get_json()
        task = {
            "task_id": int(time.time()),
            "description": data.get('description', 'New task'),
            "status": "pending",
            "created": datetime.now().isoformat()
        }
        return jsonify(task)
    except Exception as e:
        return jsonify({"error": "Task creation failed"}), 500

if __name__ == '__main__':
    print("🚀 MindMorph AI Server")
    print(f"🌐 http://127.0.0.1:5000")
    print(f"💬 Ready for chat!")
    
    try:
        app.run(host='127.0.0.1', port=5000, debug=False, threaded=True, use_reloader=False)
    except KeyboardInterrupt:
        print("\n👋 Server shutting down gracefully...")
    except Exception as e:
        print(f"❌ Server error: {e}")
    
    print("Server stopped.")