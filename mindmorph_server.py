#!/usr/bin/env python3
"""
MindMorph AI - Single Command Server
Production-ready deployment
"""

import os
import sys
import json
import requests
import time
from flask import Flask, request, jsonify, send_from_directory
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

    def get_ai_response(self, message, user_id="anonymous"):
        """Get AI response from Groq API"""
        logger.info(f"Processing message: {message[:50]}...")
        
        try:
            headers = {
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.groq_model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a compassionate mental health AI assistant named MindMorph. Provide supportive, empathetic responses to help users with their mental wellness. Be understanding, empathetic, and helpful. If someone mentions crisis topics like suicide, self-harm, or violence, prioritize their safety and suggest professional help immediately."
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            logger.info("Calling Groq API...")
            response = requests.post(self.groq_url, headers=headers, json=payload, timeout=30)
            logger.info(f"Groq API response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content']
                logger.info(f"AI response generated successfully: {ai_response[:100]}...")
                return {
                    "response": ai_response,
                    "sentiment": "supportive",
                    "emotion": "empathetic",
                    "status": "success"
                }
            else:
                logger.error(f"Groq API error: {response.status_code} - {response.text}")
                raise Exception(f"API Error: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"AI response error: {str(e)}")
            
            # Crisis-aware fallback
            if any(word in message.lower() for word in ['suicide', 'kill myself', 'hurt myself', 'end it', 'cut']):
                return {
                    "response": "I'm really concerned about you. Please reach out to a mental health professional or crisis helpline immediately. In the US, call 988. Your life has value and there are people who want to help.",
                    "sentiment": "crisis",
                    "emotion": "concerned",
                    "status": "crisis_response"
                }
            
            return {
                "response": f"I'm experiencing some technical difficulties with my AI system right now, but I'm still here to support you. How are you feeling today? What's on your mind? (Error: {str(e)[:100]})",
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

@app.route('/js/<path:filename>')
def serve_js(filename):
    try:
        with open(f'js/{filename}', 'r', encoding='utf-8') as f:
            content = f.read()
        return content, 200, {'Content-Type': 'application/javascript'}
    except FileNotFoundError:
        return f"JavaScript file {filename} not found", 404

@app.route('/styles/<path:filename>')
def serve_css(filename):
    try:
        with open(f'styles/{filename}', 'r', encoding='utf-8') as f:
            content = f.read()
        return content, 200, {'Content-Type': 'text/css'}
    except FileNotFoundError:
        return f"CSS file {filename} not found", 404

@app.route('/theme-test')
def theme_test():
    try:
        with open('theme-test.html', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "Theme test page not found", 404

@app.route('/<path:filename>')
def serve_html(filename):
    if filename.endswith('.html'):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return f"Page {filename} not found", 404
    else:
        return "File not found", 404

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
    # Load server configuration from environment variables
    host = os.getenv('SERVER_HOST', '127.0.0.1')
    port = int(os.getenv('SERVER_PORT', '5000'))
    debug = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
    
    print("🚀 MindMorph AI Server")
    print(f"🌐 http://{host}:{port}")
    print(f"💬 Ready for chat!")
    print(f"🔧 Debug mode: {'enabled' if debug else 'disabled'}")
    
    try:
        app.run(host=host, port=port, debug=debug, threaded=True, use_reloader=False)
    except Exception as e:
        print(f"❌ Error: {e}")
    print("Server stopped.")