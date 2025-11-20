"""
MindMorph AI - Mental Health Chatbot NLP Model
Integrates Hugging Face transformers for sentiment analysis, intent classification, and response generation
"""

import os
import json
import requests
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    pipeline,
    GPT2LMHeadModel,
    AutoModelForCausalLM
)
import torch
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MindMorphAI:
    def __init__(self):
        """Initialize the AI model with multiple components"""
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Using device: {self.device}")
        
        # Groq API configuration
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable is required")
        self.groq_api_url = "https://api.groq.com/openai/v1/chat/completions"
        
        # Initialize models
        self.load_sentiment_model()
        self.load_response_generator()
        self.load_mental_health_responses()
        
    def load_sentiment_model(self):
        """Load sentiment analysis and emotion detection models"""
        try:
            # Sentiment analysis pipeline
            self.sentiment_analyzer = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                device=0 if self.device == "cuda" else -1
            )
            
            # Emotion detection pipeline
            self.emotion_analyzer = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                device=0 if self.device == "cuda" else -1
            )
            
            logger.info("Sentiment and emotion models loaded successfully")
        except Exception as e:
            logger.error(f"Error loading sentiment models: {e}")
            # Fallback to basic models
            self.sentiment_analyzer = pipeline("sentiment-analysis")
            self.emotion_analyzer = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base")
    
    def load_response_generator(self):
        """Load conversational AI model for response generation"""
        try:
            # Use DialoGPT for better conversational responses
            self.response_tokenizer = AutoTokenizer.from_pretrained("microsoft/DialoGPT-medium")
            self.response_model = AutoModelForCausalLM.from_pretrained("microsoft/DialoGPT-medium")
            
            if self.response_tokenizer.pad_token is None:
                self.response_tokenizer.pad_token = self.response_tokenizer.eos_token
            
            logger.info("Response generation model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading response model: {e}")
            # Fallback to GPT-2
            self.response_tokenizer = AutoTokenizer.from_pretrained("gpt2")
            self.response_model = GPT2LMHeadModel.from_pretrained("gpt2")
            if self.response_tokenizer.pad_token is None:
                self.response_tokenizer.pad_token = self.response_tokenizer.eos_token
    
    def load_mental_health_responses(self):
        """Initialize response system - will use real AI generation only"""
        # Only keep minimal crisis responses for safety
        self.crisis_resources = {
            "crisis_helpline": "If you're having thoughts of self-harm, please reach out to a mental health professional immediately. National Suicide Prevention Lifeline: 988",
            "emergency": "This seems like an emergency situation. Please contact emergency services (911) or go to your nearest emergency room."
        }
    
    def analyze_sentiment_and_emotion(self, text):
        """Analyze sentiment and emotion of user input"""
        try:
            # Get sentiment
            sentiment_result = self.sentiment_analyzer(text)[0]
            
            # Get emotion
            emotion_result = self.emotion_analyzer(text)[0]
            
            return {
                "sentiment": {
                    "label": sentiment_result["label"],
                    "score": sentiment_result["score"]
                },
                "emotion": {
                    "label": emotion_result["label"],
                    "score": emotion_result["score"]
                }
            }
        except Exception as e:
            logger.error(f"Error in sentiment/emotion analysis: {e}")
            return {
                "sentiment": {"label": "NEUTRAL", "score": 0.5},
                "emotion": {"label": "neutral", "score": 0.5}
            }
    
    def classify_intent(self, text, sentiment_data):
        """Classify the intent based on text and sentiment"""
        text_lower = text.lower()
        emotion = sentiment_data["emotion"]["label"].lower()
        sentiment = sentiment_data["sentiment"]["label"].lower()
        
        # Crisis detection keywords
        crisis_keywords = ["suicide", "kill myself", "end it all", "don't want to live", "hurt myself", "self harm"]
        if any(keyword in text_lower for keyword in crisis_keywords):
            return "crisis"
        
        # Emotion-based intent classification
        if emotion in ["sadness", "grief", "disappointment"]:
            return "depression"
        elif emotion in ["fear", "nervousness", "anxiety"]:
            return "anxiety" 
        elif emotion in ["anger", "annoyance", "frustration"]:
            return "stress"
        elif emotion in ["joy", "happiness", "excitement", "optimism"]:
            return "positive"
        elif emotion == "surprise":
            return "neutral"
        
        # Keyword-based fallback
        if any(word in text_lower for word in ["stress", "overwhelm", "pressure", "busy"]):
            return "stress"
        elif any(word in text_lower for word in ["anxious", "worried", "nervous", "panic"]):
            return "anxiety"
        elif any(word in text_lower for word in ["sad", "depressed", "down", "hopeless"]):
            return "depression"
        elif any(word in text_lower for word in ["happy", "great", "awesome", "excited"]):
            return "positive"
        
        return "neutral"
    
    def generate_groq_response(self, user_input, emotion, intent, conversation_history=None):
        """Generate response using Groq API - Real AI responses!"""
        try:
            # Create mental health focused system prompt
            system_prompt = """You are MindMorph AI, a compassionate mental health support assistant. You provide empathetic, understanding, and helpful responses to people seeking emotional support.

Key guidelines:
- Be warm, empathetic, and non-judgmental
- Keep responses conversational and supportive (2-3 sentences)
- Acknowledge the user's emotions and validate their feelings
- Offer gentle guidance or coping strategies when appropriate
- If someone seems in crisis, encourage professional help gently
- Use "I" statements to show you're listening (e.g., "I hear that you're feeling...")
- Be encouraging but realistic"""

            # Build context-aware user message
            context_msg = user_input
            if conversation_history:
                recent_context = " | ".join(conversation_history[-2:])  # Last 2 for context
                context_msg = f"Previous context: {recent_context}\n\nCurrent message: {user_input}"
            
            # Add emotion and intent context
            enhanced_msg = f"[User's emotion: {emotion}, Intent: {intent}]\n{context_msg}"

            headers = {
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": "llama-3.1-8b-instant",  # Working Groq model
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": enhanced_msg}
                ],
                "max_tokens": 200,
                "temperature": 0.7,
                "top_p": 0.9,
                "stream": False
            }

            response = requests.post(
                self.groq_api_url,
                headers=headers,
                json=data,
                timeout=15
            )

            if response.status_code == 200:
                result = response.json()
                if "choices" in result and result["choices"]:
                    ai_response = result["choices"][0]["message"]["content"].strip()
                    
                    # Clean up the response
                    if ai_response:
                        # Remove any system artifacts
                        ai_response = ai_response.replace("[Assistant]", "").replace("[AI]", "").strip()
                        return ai_response
            else:
                logger.error(f"Groq API error {response.status_code}: {response.text}")
                
        except Exception as e:
            logger.error(f"Error calling Groq API: {e}")
            
        return None
    
    def generate_response(self, user_input, conversation_history=None):
        """Generate appropriate response based on user input and context"""
        try:
            # Analyze sentiment and emotion
            analysis = self.analyze_sentiment_and_emotion(user_input)
            
            # Classify intent
            intent = self.classify_intent(user_input, analysis)
            
            # For crisis situations, provide resources but still try AI generation
            crisis_detected = intent == "crisis"
            
            # Generate AI response using Groq API
            ai_response = self.generate_groq_response(
                user_input, 
                analysis["emotion"]["label"], 
                intent, 
                conversation_history
            )
            
            # Process the response
            if ai_response and len(ai_response.strip()) > 10:
                # Use Groq AI-generated response
                final_response = ai_response
                source = "groq_api"
                
                # Add crisis resource if needed
                if crisis_detected:
                    final_response += f"\n\n⚠️ {self.crisis_resources['crisis_helpline']}"
            else:
                # Fallback if API fails
                if crisis_detected:
                    final_response = self.crisis_resources["crisis_helpline"]
                    source = "safety_protocol"
                else:
                    final_response = "I'm having trouble connecting to my AI services right now. Could you try again in a moment?"
                    source = "connection_error"
            
            return {
                "response": final_response,
                "sentiment": analysis["sentiment"],
                "emotion": analysis["emotion"], 
                "intent": intent,
                "confidence": analysis["sentiment"]["score"],
                "source": source,
                "needs_api": source == "api_needed"
            }
            
        except Exception as e:
            logger.error(f"Error in generate_response: {e}")
            return {
                "response": "I'm experiencing technical difficulties with my AI connection. Please try again in a moment.",
                "sentiment": {"label": "NEUTRAL", "score": 0.5},
                "emotion": {"label": "neutral", "score": 0.5},
                "intent": "neutral",
                "confidence": 0.5,
                "source": "error_fallback",
                "needs_api": False
            }

# Initialize the AI model
ai_model = MindMorphAI()

# Flask API
app = Flask(__name__)
CORS(app)  # Enable CORS for web integration

@app.route('/chat', methods=['POST'])
def chat_endpoint():
    """Main chat endpoint for web integration"""
    try:
        data = request.json
        user_input = data.get('message', '')
        conversation_history = data.get('history', [])
        
        if not user_input:
            return jsonify({"error": "No message provided"}), 400
        
        # Generate response
        result = ai_model.generate_response(user_input, conversation_history)
        
        # Add timestamp
        result['timestamp'] = datetime.now().isoformat()
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        return jsonify({
            "error": "Internal server error",
            "response": "I'm sorry, I'm having trouble processing your message right now. Please try again.",
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

@app.route('/analyze', methods=['POST'])
def analyze_endpoint():
    """Endpoint for sentiment and emotion analysis only"""
    try:
        data = request.json
        text = data.get('text', '')
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        analysis = ai_model.analyze_sentiment_and_emotion(text)
        intent = ai_model.classify_intent(text, analysis)
        
        return jsonify({
            "sentiment": analysis["sentiment"],
            "emotion": analysis["emotion"],
            "intent": intent,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in analyze endpoint: {e}")
        return jsonify({"error": "Analysis failed"}), 500

if __name__ == '__main__':
    # Test the model
    print("Testing MindMorph AI Model...")
    
    test_messages = [
        "I'm feeling really anxious about my exams tomorrow",
        "I've been feeling really down lately and nothing seems to help",
        "I'm having such a great day! Everything is going perfectly",
        "I'm so stressed with work and I don't know how to cope"
    ]
    
    for msg in test_messages:
        print(f"\nInput: {msg}")
        result = ai_model.generate_response(msg)
        print(f"Response: {result['response']}")
        print(f"Emotion: {result['emotion']['label']} ({result['emotion']['score']:.2f})")
        print(f"Intent: {result['intent']}")
        print("-" * 50)
    
    # Start Flask server
    print("\nStarting MindMorph AI Server...")
    app.run(debug=False, host='localhost', port=5000, threaded=True)