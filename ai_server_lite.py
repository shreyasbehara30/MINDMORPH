"""
MindMorph AI - Lightweight Server (Groq API Only)
Simple server that uses only Groq API for responses without heavy ML models
"""

import os
import json
import requests
import re
import smtplib
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
from flask import Flask, request, jsonify
from flask_cors import CORS
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TaskManager:
    def __init__(self):
        self.tasks = []
        self.task_id_counter = 1
    
    def extract_task_from_message(self, message):
        """Extract task information from user message"""
        message_lower = message.lower()
        
        # Task indicators
        task_keywords = [
            "remind me", "schedule", "set reminder", "i need to", "i have to",
            "don't forget", "make sure i", "help me remember", "task", "appointment",
            "meeting", "deadline", "due", "tomorrow", "next week", "later"
        ]
        
        if not any(keyword in message_lower for keyword in task_keywords):
            return None
        
        # Extract time indicators
        time_patterns = {
            "tomorrow": timedelta(days=1),
            "next week": timedelta(days=7),
            "in 2 days": timedelta(days=2),
            "in 3 days": timedelta(days=3),
            "monday": self._get_next_weekday(0),
            "tuesday": self._get_next_weekday(1),
            "wednesday": self._get_next_weekday(2),
            "thursday": self._get_next_weekday(3),
            "friday": self._get_next_weekday(4),
            "saturday": self._get_next_weekday(5),
            "sunday": self._get_next_weekday(6),
        }
        
        due_date = datetime.now() + timedelta(hours=24)  # Default: 24 hours
        
        for time_word, delta in time_patterns.items():
            if time_word in message_lower:
                due_date = datetime.now() + delta
                break
        
        # Extract task description
        task_desc = message
        for keyword in task_keywords:
            if keyword in message_lower:
                # Try to extract what comes after the keyword
                parts = message.split(keyword, 1)
                if len(parts) > 1:
                    task_desc = parts[1].strip()
                break
        
        return {
            "description": task_desc,
            "due_date": due_date,
            "priority": "medium"
        }
    
    def _get_next_weekday(self, weekday):
        """Get next occurrence of a weekday (0=Monday)"""
        days_ahead = weekday - datetime.now().weekday()
        if days_ahead <= 0:  # Target day already happened this week
            days_ahead += 7
        return timedelta(days=days_ahead)
    
    def create_task(self, user_id, task_info):
        """Create a new task"""
        task = {
            "id": self.task_id_counter,
            "user_id": user_id,
            "description": task_info["description"],
            "due_date": task_info["due_date"].isoformat(),
            "priority": task_info.get("priority", "medium"),
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        self.tasks.append(task)
        self.task_id_counter += 1
        return task
    
    def get_user_tasks(self, user_id):
        """Get all tasks for a user"""
        return [task for task in self.tasks if task["user_id"] == user_id and task["status"] == "pending"]

class EmailNotificationService:
    def __init__(self):
        # Email configuration (you can set these via environment variables)
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.email_user = os.getenv("EMAIL_USER", "your-email@gmail.com")
        self.email_password = os.getenv("EMAIL_PASSWORD", "your-app-password")
    
    def send_task_reminder(self, user_email, task):
        """Send task reminder email"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_user
            msg['To'] = user_email
            msg['Subject'] = "MindMorph Task Reminder"
            
            body = f"""
            Hi there!
            
            This is a friendly reminder from MindMorph AI about your task:
            
            📋 Task: {task['description']}
            📅 Due: {datetime.fromisoformat(task['due_date']).strftime('%Y-%m-%d %H:%M')}
            🎯 Priority: {task['priority'].title()}
            
            You've got this! Remember, taking small steps towards your goals is part of your wellness journey.
            
            Best regards,
            MindMorph AI Team
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_user, self.email_password)
            text = msg.as_string()
            server.sendmail(self.email_user, user_email, text)
            server.quit()
            
            logger.info(f"Task reminder email sent to {user_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False

class MindMorphAI:
    def __init__(self):
        """Initialize with Groq API only"""
        self.task_manager = TaskManager()
        self.email_service = EmailNotificationService()
        # Groq API configuration
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable is required")
        self.groq_api_url = "https://api.groq.com/openai/v1/chat/completions"
        
        logger.info("MindMorph AI initialized with Groq API")
        
    def analyze_sentiment_simple(self, text):
        """Simple sentiment analysis based on keywords"""
        text_lower = text.lower()
        
        # Positive keywords
        positive_words = ['happy', 'great', 'awesome', 'wonderful', 'amazing', 'excellent', 'good', 'love', 'joy', 'excited', 'grateful']
        # Negative keywords
        negative_words = ['sad', 'terrible', 'awful', 'hate', 'angry', 'frustrated', 'depressed', 'anxious', 'worried', 'stressed', 'upset']
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment = "POSITIVE"
            score = 0.7 + (positive_count * 0.1)
        elif negative_count > positive_count:
            sentiment = "NEGATIVE"  
            score = 0.3 - (negative_count * 0.1)
        else:
            sentiment = "NEUTRAL"
            score = 0.5
            
        # Clamp score between 0 and 1
        score = max(0.0, min(1.0, score))
        
        return {
            "sentiment": {"label": sentiment, "score": score},
            "emotion": {"label": self.detect_emotion_simple(text_lower), "score": score}
        }
    
    def detect_emotion_simple(self, text_lower):
        """Simple emotion detection"""
        if any(word in text_lower for word in ['anxious', 'nervous', 'worried', 'panic', 'fear']):
            return "anxiety"
        elif any(word in text_lower for word in ['sad', 'depressed', 'down', 'hopeless', 'grief']):
            return "sadness"
        elif any(word in text_lower for word in ['angry', 'mad', 'furious', 'rage']):
            return "anger"
        elif any(word in text_lower for word in ['happy', 'joy', 'excited', 'cheerful']):
            return "joy"
        else:
            return "neutral"
    
    def classify_intent(self, text, sentiment_data):
        """Classify intent based on keywords and sentiment"""
        text_lower = text.lower()
        
        # Crisis detection - expanded keywords
        crisis_keywords = [
            "suicide", "kill myself", "end it all", "don't want to live", 
            "hurt myself", "self harm", "jump off", "end my life", 
            "want to die", "better off dead", "no point in living",
            "cut my", "harm myself", "overdose", "can't go on"
        ]
        if any(keyword in text_lower for keyword in crisis_keywords):
            return "crisis"
        
        # Task/scheduling detection
        task_keywords = [
            "remind me", "schedule", "set reminder", "i need to", "i have to",
            "don't forget", "make sure i", "help me remember", "task", "appointment",
            "meeting", "deadline", "due", "tomorrow", "next week"
        ]
        if any(keyword in text_lower for keyword in task_keywords):
            return "task_creation"
        
        # Other intents
        if any(word in text_lower for word in ["help", "support", "need"]):
            return "help_seeking"
        elif any(word in text_lower for word in ["goal", "plan", "want to"]):
            return "goal_setting" 
        elif any(word in text_lower for word in ["grateful", "thank", "appreciate"]):
            return "gratitude"
        elif sentiment_data["emotion"]["label"] == "anxiety":
            return "anxiety"
        elif sentiment_data["emotion"]["label"] == "sadness":
            return "depression"
        elif sentiment_data["emotion"]["label"] == "anger":
            return "stress"
        else:
            return "general"
    
    def generate_groq_response(self, user_input, emotion, intent, conversation_history=None):
        """Generate response using Groq API"""
        try:
            # Mental health focused system prompt
            system_prompt = """You are MindMorph AI, a compassionate mental health support assistant. You provide empathetic, understanding, and helpful responses to people seeking emotional support.

Key guidelines:
- Be warm, empathetic, and non-judgmental
- Keep responses conversational and supportive (2-3 sentences max)  
- Acknowledge the user's emotions and validate their feelings
- Offer gentle guidance or coping strategies when appropriate
- If someone seems in crisis, encourage professional help gently
- Use "I" statements to show you're listening (e.g., "I hear that you're feeling...")
- Be encouraging but realistic
- Sound human and caring, not robotic"""

            # Build context-aware message
            context_msg = user_input
            if conversation_history and len(conversation_history) > 0:
                recent_context = " | ".join(conversation_history[-2:])
                context_msg = f"Previous: {recent_context}\nNow: {user_input}"
            
            # Add emotion context  
            enhanced_msg = f"[User emotion: {emotion}, Intent: {intent}]\n{context_msg}"

            headers = {
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": enhanced_msg}
                ],
                "max_tokens": 150,
                "temperature": 0.7,
                "top_p": 0.9,
                "stream": False
            }

            response = requests.post(
                self.groq_api_url,
                headers=headers,
                json=data,
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()
                if "choices" in result and result["choices"]:
                    ai_response = result["choices"][0]["message"]["content"].strip()
                    if ai_response:
                        # Clean response
                        ai_response = ai_response.replace("[Assistant]", "").replace("[AI]", "").strip()
                        return ai_response
            else:
                logger.error(f"Groq API error {response.status_code}: {response.text}")
                
        except Exception as e:
            logger.error(f"Error calling Groq API: {e}")
            
        return None
    
    def generate_response(self, user_input, conversation_history=None):
        """Generate complete response with analysis"""
        try:
            # Analyze sentiment and emotion  
            analysis = self.analyze_sentiment_simple(user_input)
            
            # Classify intent
            intent = self.classify_intent(user_input, analysis)
            
            # Generate AI response
            ai_response = self.generate_groq_response(
                user_input,
                analysis["emotion"]["label"],
                intent, 
                conversation_history
            )
            
            # Fallback responses if API fails
            if not ai_response:
                fallback_responses = {
                    "anxiety": "I hear that you're feeling anxious. That sounds really difficult. Take a deep breath with me - in for 4, hold for 4, out for 4. You're going to get through this.",
                    "depression": "I can sense you're going through a tough time. Your feelings are valid, and it's okay to not be okay. What's one small thing that usually brings you a tiny bit of comfort?",
                    "stress": "It sounds like you're dealing with a lot right now. That pressure can feel overwhelming. Let's think about what's most important today - can we break it down into smaller pieces?",
                    "help_seeking": "I'm really glad you reached out. That takes courage. I'm here to listen and support you. What's been weighing on your mind the most?",
                    "gratitude": "It's beautiful that you're taking time to acknowledge the good things. Gratitude can be such a powerful practice for our mental well-being.",
                    "general": "I'm here with you. Thank you for sharing what's on your mind. How are you feeling right now in this moment?"
                }
                ai_response = fallback_responses.get(intent, fallback_responses["general"])
            
            # Handle task creation if detected
            task_created = None
            if intent == "task_creation":
                task_info = self.task_manager.extract_task_from_message(user_input)
                if task_info:
                    # Create task (using 'test_user' for now, in real app would use actual user ID)
                    task_created = self.task_manager.create_task("test_user", task_info)
                    
                    # Enhance the AI response to acknowledge task creation
                    task_confirmation = f"\n\n✅ I've created a reminder for you: '{task_info['description']}' due on {task_info['due_date'].strftime('%B %d, %Y at %I:%M %p')}. I'll help you stay on track with your goals!"
                    ai_response = ai_response + task_confirmation

            return {
                "response": ai_response,
                "sentiment": analysis["sentiment"],
                "emotion": analysis["emotion"],
                "intent": intent,
                "confidence": analysis["sentiment"]["score"], 
                "source": "groq_api" if ai_response else "fallback",
                "task_created": task_created
            }
            
        except Exception as e:
            logger.error(f"Error in generate_response: {e}")
            return {
                "response": "I'm here to listen and support you. Could you tell me a bit more about how you're feeling?",
                "sentiment": {"label": "NEUTRAL", "score": 0.5},
                "emotion": {"label": "neutral", "score": 0.5},
                "intent": "general",
                "confidence": 0.5,
                "source": "error_fallback"
            }

# Initialize the AI model
ai_model = MindMorphAI()

# Flask API
app = Flask(__name__)
CORS(app)

@app.route('/chat', methods=['POST'])
def chat_endpoint():
    """Main chat endpoint"""
    try:
        data = request.json
        user_input = data.get('message', '')
        conversation_history = data.get('history', [])
        
        if not user_input:
            return jsonify({"error": "No message provided"}), 400
        
        result = ai_model.generate_response(user_input, conversation_history)
        result['timestamp'] = datetime.now().isoformat()
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        return jsonify({
            "error": "Internal server error",
            "response": "I'm here to support you. Could you try sending your message again?",
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/tasks', methods=['GET'])
def get_tasks():
    """Get user tasks"""
    try:
        user_id = request.args.get('user_id', 'test_user')
        tasks = ai_model.task_manager.get_user_tasks(user_id)
        return jsonify({"tasks": tasks})
    except Exception as e:
        logger.error(f"Error getting tasks: {e}")
        return jsonify({"error": "Failed to get tasks"}), 500

@app.route('/tasks', methods=['POST'])
def create_task():
    """Create a new task"""
    try:
        data = request.json
        user_id = data.get('user_id', 'test_user')
        description = data.get('description', '')
        due_date_str = data.get('due_date', '')
        
        if not description:
            return jsonify({"error": "Task description required"}), 400
        
        # Parse due date or use default
        try:
            due_date = datetime.fromisoformat(due_date_str) if due_date_str else datetime.now() + timedelta(hours=24)
        except ValueError:
            due_date = datetime.now() + timedelta(hours=24)
        
        task_info = {
            "description": description,
            "due_date": due_date,
            "priority": data.get('priority', 'medium')
        }
        
        task = ai_model.task_manager.create_task(user_id, task_info)
        return jsonify({"task": task, "message": "Task created successfully"})
        
    except Exception as e:
        logger.error(f"Error creating task: {e}")
        return jsonify({"error": "Failed to create task"}), 500

@app.route('/send-reminder', methods=['POST'])
def send_reminder():
    """Send email reminder for a task"""
    try:
        data = request.json
        user_email = data.get('email', '')
        task_id = data.get('task_id', 0)
        
        if not user_email:
            return jsonify({"error": "Email required"}), 400
        
        # Find the task
        task = None
        for t in ai_model.task_manager.tasks:
            if t['id'] == task_id:
                task = t
                break
        
        if not task:
            return jsonify({"error": "Task not found"}), 404
        
        # Send email
        success = ai_model.email_service.send_task_reminder(user_email, task)
        
        if success:
            return jsonify({"message": "Reminder sent successfully"})
        else:
            return jsonify({"error": "Failed to send reminder"}), 500
            
    except Exception as e:
        logger.error(f"Error sending reminder: {e}")
        return jsonify({"error": "Failed to send reminder"}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

if __name__ == '__main__':
    print("🚀 MindMorph AI - Groq-Powered Server Starting...")
    print("   Server: http://127.0.0.1:5000")  
    print("   Health: http://127.0.0.1:5000/health")
    print("   Using Groq API for intelligent responses")
    print("   Ready to help with your mental wellness!")
    
    try:
        app.run(debug=False, host='127.0.0.1', port=5000, threaded=True, use_reloader=False)
    except Exception as e:
        print(f"❌ Server error: {e}")
        print("Press Enter to exit...")
        input()