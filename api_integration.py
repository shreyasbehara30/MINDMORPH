"""
Real AI API Integration Options for MindMorph

Choose one of these options for real NLP responses:
"""

import os
import requests
import json
from typing import Dict, Any, Optional

class AIAPIIntegration:
    def __init__(self, api_choice: str = "openai", api_key: str = None):
        self.api_choice = api_choice.lower()
        self.api_key = api_key
        
    def generate_real_ai_response(self, user_input: str, emotion: str, intent: str, conversation_history: list = None) -> Optional[str]:
        """Generate response using real AI APIs"""
        
        if self.api_choice == "openai" and self.api_key:
            return self._openai_response(user_input, emotion, intent, conversation_history)
        elif self.api_choice == "anthropic" and self.api_key:
            return self._anthropic_response(user_input, emotion, intent, conversation_history)
        elif self.api_choice == "gemini" and self.api_key:
            return self._gemini_response(user_input, emotion, intent, conversation_history)
        elif self.api_choice == "huggingface" and self.api_key:
            return self._huggingface_response(user_input, emotion, intent, conversation_history)
        else:
            return None
    
    def _create_mental_health_prompt(self, user_input: str, emotion: str, intent: str) -> str:
        """Create specialized prompt for mental health conversations"""
        return f"""You are MindMorph AI, a compassionate mental health support assistant. 

User's current emotion: {emotion}
Detected intent: {intent}
User message: "{user_input}"

Respond with empathy, understanding, and helpful guidance. Keep responses:
- Supportive and non-judgmental
- 2-3 sentences maximum
- Encouraging but realistic
- Professional yet warm

If this seems like a crisis situation, acknowledge their feelings and gently suggest professional help.

Response:"""

    def _openai_response(self, user_input: str, emotion: str, intent: str, conversation_history: list = None) -> Optional[str]:
        """OpenAI GPT integration"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            messages = [
                {"role": "system", "content": "You are MindMorph AI, a compassionate mental health support assistant. Provide empathetic, helpful responses in 2-3 sentences."}
            ]
            
            if conversation_history:
                for msg in conversation_history[-3:]:  # Last 3 for context
                    messages.append({"role": "user", "content": msg})
            
            messages.append({
                "role": "user", 
                "content": self._create_mental_health_prompt(user_input, emotion, intent)
            })
            
            data = {
                "model": "gpt-3.5-turbo",  # or "gpt-4" for better quality
                "messages": messages,
                "max_tokens": 150,
                "temperature": 0.7
            }
            
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"].strip()
            
        except Exception as e:
            print(f"OpenAI API error: {e}")
            
        return None
    
    def _anthropic_response(self, user_input: str, emotion: str, intent: str, conversation_history: list = None) -> Optional[str]:
        """Anthropic Claude integration"""
        try:
            headers = {
                "x-api-key": self.api_key,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            prompt = self._create_mental_health_prompt(user_input, emotion, intent)
            if conversation_history:
                context = "\n".join(conversation_history[-3:])
                prompt = f"Previous context: {context}\n\n{prompt}"
            
            data = {
                "model": "claude-3-sonnet-20240229",
                "max_tokens": 150,
                "messages": [{"role": "user", "content": prompt}]
            }
            
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()["content"][0]["text"].strip()
                
        except Exception as e:
            print(f"Anthropic API error: {e}")
            
        return None
    
    def _gemini_response(self, user_input: str, emotion: str, intent: str, conversation_history: list = None) -> Optional[str]:
        """Google Gemini integration"""
        try:
            prompt = self._create_mental_health_prompt(user_input, emotion, intent)
            if conversation_history:
                context = "\n".join(conversation_history[-3:])
                prompt = f"Previous context: {context}\n\n{prompt}"
            
            data = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "maxOutputTokens": 150,
                    "temperature": 0.7
                }
            }
            
            response = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.api_key}",
                headers={"Content-Type": "application/json"},
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if "candidates" in result and result["candidates"]:
                    return result["candidates"][0]["content"]["parts"][0]["text"].strip()
                    
        except Exception as e:
            print(f"Gemini API error: {e}")
            
        return None
    
    def _huggingface_response(self, user_input: str, emotion: str, intent: str, conversation_history: list = None) -> Optional[str]:
        """Hugging Face Inference API integration"""
        try:
            headers = {"Authorization": f"Bearer {self.api_key}"}
            
            # Use a mental health fine-tuned model or general conversational model
            model_url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-large"
            
            # Prepare input with context
            prompt = user_input
            if conversation_history:
                context = " ".join(conversation_history[-2:])
                prompt = f"{context} {user_input}"
            
            data = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 100,
                    "temperature": 0.7,
                    "do_sample": True
                }
            }
            
            response = requests.post(model_url, headers=headers, json=data, timeout=15)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and result:
                    return result[0].get("generated_text", "").replace(prompt, "").strip()
                    
        except Exception as e:
            print(f"HuggingFace API error: {e}")
            
        return None


# Integration function for model.py
def integrate_real_ai_api(api_choice: str, api_key: str):
    """
    Add this to your model.py MindMorphAI class:
    
    def __init__(self):
        # ... existing code ...
        self.ai_api = AIAPIIntegration(api_choice="openai", api_key="your_api_key_here")
    
    def generate_response(self, user_input, conversation_history=None):
        # ... existing analysis code ...
        
        # Replace the AI generation section with:
        ai_response = self.ai_api.generate_real_ai_response(
            user_input, 
            analysis["emotion"]["label"], 
            intent, 
            conversation_history
        )
        
        if ai_response:
            final_response = ai_response
            source = f"{self.ai_api.api_choice}_api"
        else:
            final_response = "I'm having trouble connecting to my AI services right now."
            source = "connection_error"
    """
    pass
