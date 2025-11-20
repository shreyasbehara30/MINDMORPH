# MindMorph AI Integration Guide

## 🚀 What's Been Updated

Your MindMorph platform has been upgraded from static keyword-based responses to a sophisticated AI model using Hugging Face transformers!

## ✨ New AI Features

### 1. **Advanced Sentiment Analysis**
- Uses `cardiffnlp/twitter-roberta-base-sentiment-latest` for accurate emotion detection
- Provides confidence scores and detailed emotion classification

### 2. **Intent Classification** 
- Automatically detects user intent (crisis, anxiety, depression, stress, positive, neutral)
- Handles mental health scenarios with specialized responses

### 3. **Dynamic Response Generation**
- Uses Microsoft DialoGPT for conversational AI responses
- Fallback to curated mental health responses for safety
- Context-aware conversations using chat history

### 4. **Enhanced Chat UI**
- Beautiful message bubbles with emotion badges
- Mood scores and confidence indicators
- Real-time AI analysis display

## 🛠 Setup Instructions

### 1. Install Dependencies
```bash
# Option 1: Use the batch file (Windows)
start_ai_server.bat

# Option 2: Manual installation
pip install torch transformers flask flask-cors numpy pandas
```

### 2. Start the AI Server
```bash
# Method 1: Using Python directly
python model.py

# Method 2: Using the startup script
python start_ai_server.py

# Method 3: Using batch file (Windows)
start_ai_server.bat
```

### 3. Test the AI Model
```bash
python test_ai.py
```

## 🔧 API Endpoints

### `/chat` - Main Chat Endpoint
**POST** request with JSON body:
```json
{
    "message": "I'm feeling anxious about my presentation",
    "history": ["Previous message 1", "Previous message 2"]
}
```

**Response:**
```json
{
    "response": "I understand that presentations can be nerve-wracking...",
    "sentiment": {
        "label": "NEGATIVE", 
        "score": 0.85
    },
    "emotion": {
        "label": "anxiety",
        "score": 0.92
    },
    "intent": "anxiety",
    "confidence": 0.85,
    "source": "generated",
    "timestamp": "2024-09-13T10:30:00"
}
```

### `/analyze` - Analysis Only
**POST** request for sentiment/emotion analysis without response generation.

### `/health` - Health Check
**GET** request to check if the AI server is running.

## 📱 Frontend Integration

The chat system now automatically:
1. **Sends messages** to the AI API instead of using static responses
2. **Displays rich analysis** including emotion badges and mood scores  
3. **Shows AI confidence** and response source
4. **Handles errors gracefully** with fallback responses

## 🎨 New UI Elements

### Message Display
- **User messages**: Blue gradient with analysis badges
- **AI responses**: Purple gradient with confidence indicators
- **Emotion badges**: Color-coded by emotion type
- **Timestamps**: Clear message timing
- **Loading states**: Spinner while AI processes

### Emotion Color Coding
- 🟢 **Joy/Happiness**: Green badges
- 🔴 **Sadness/Depression**: Red badges  
- 🟡 **Anxiety/Fear**: Yellow badges
- 🟣 **Neutral**: Purple badges
- 🔵 **Anger**: Blue badges

## 🔒 Safety Features

### Crisis Detection
- Automatic detection of crisis-related keywords
- Always uses curated professional responses for safety
- High confidence threshold for crisis classification

### Fallback System
- If AI model fails, falls back to keyword-based responses
- Error handling ensures chat never breaks
- Offline-capable with basic functionality

## 🚦 Usage Workflow

1. **User sends message** → Frontend captures input
2. **API call** → Message sent to `/chat` endpoint  
3. **AI Analysis** → Sentiment, emotion, and intent detection
4. **Response Generation** → Context-aware AI response or curated response
5. **UI Update** → Rich display with analysis data
6. **Database Save** → Enhanced message data stored in Firestore

## 📊 Monitoring & Analytics

The new system provides:
- **Emotion tracking** over time
- **Intent patterns** for user behavior analysis  
- **AI confidence metrics** for system performance
- **Response source tracking** (generated vs curated vs fallback)

## 🐛 Troubleshooting

### Server Won't Start
1. Check Python installation: `python --version`
2. Install dependencies: `pip install -r requirements.txt`
3. Check port 5000 availability
4. Look at console logs for specific errors

### AI Responses Not Working
1. Verify server is running at `http://localhost:5000/health`
2. Check browser console for API call errors
3. Test with `test_ai.py` script
4. Fallback responses should still work

### Performance Issues
1. First model load takes 1-2 minutes (downloading models)
2. Consider using CPU vs GPU based on your hardware
3. Reduce model size in `model.py` if needed

## 🔄 Next Steps

### Potential Enhancements
1. **Fine-tuning** on mental health specific datasets
2. **User personalization** based on conversation history
3. **Integration with professional resources** and crisis hotlines
4. **Multi-language support** for broader accessibility
5. **Voice input/output** for accessibility

### Customization Options
- Modify emotion detection thresholds in `model.py`
- Add custom response templates in `mental_health_responses`
- Adjust AI model parameters for different response styles
- Integrate additional Hugging Face models for specialized tasks

---

🎉 **Congratulations!** Your MindMorph platform now has sophisticated AI capabilities that can provide more empathetic, context-aware, and helpful responses to users' mental health needs.
