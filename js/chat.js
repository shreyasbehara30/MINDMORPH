// js/chat.js
// Handles chat UI, session logic, and real-time updates
import { auth, ensureAuth, setupSignOutButtons } from './auth.js';
import { saveMessage, listenToSessionMessages, saveMilestone, listenToMilestones } from './firestoreService.js';

let sessionId = null;
let userId = null;
let interactionCount = 0;
let moodSum = 0;
let progressPercent = 0;
let milestonesHit = new Set();

function generateSessionId() {
    return 'sess-' + Date.now() + '-' + Math.random().toString(36).substr(2, 6);
}

// AI Model API Configuration
const AI_API_BASE_URL = 'http://localhost:5000';

async function analyzeMessageWithAI(message, conversationHistory = []) {
    try {
        const response = await fetch(`${AI_API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                history: conversationHistory
            })
        });

        if (!response.ok) {
            throw new Error(`AI API error: ${response.status}`);
        }

        const result = await response.json();
        return {
            mood: result.sentiment.score,
            intent: result.intent,
            emotion: result.emotion.label,
            aiResponse: result.response,
            confidence: result.confidence,
            source: result.source
        };
    } catch (error) {
        console.error('Error calling AI API:', error);
        // Fallback to basic analysis
        return {
            mood: computeMoodScoreFallback(message),
            intent: computeIntentFallback(message),
            emotion: 'neutral',
            aiResponse: generateFallbackResponse(message),
            confidence: 0.3,
            source: 'fallback'
        };
    }
}

function computeMoodScoreFallback(message) {
    // Improved fallback mood scoring based on keywords
    const positiveWords = ['happy', 'great', 'awesome', 'wonderful', 'amazing', 'excellent', 'good', 'love', 'joy'];
    const negativeWords = ['sad', 'terrible', 'awful', 'hate', 'angry', 'frustrated', 'depressed', 'anxious', 'worried'];
    
    const lowerMessage = message.toLowerCase();
    let score = 0.5; // neutral baseline
    
    positiveWords.forEach(word => {
        if (lowerMessage.includes(word)) score += 0.1;
    });
    
    negativeWords.forEach(word => {
        if (lowerMessage.includes(word)) score -= 0.1;
    });
    
    return Math.max(0, Math.min(1, score));
}

function computeIntentFallback(message) {
    const lowerMessage = message.toLowerCase();
    
    if (lowerMessage.includes('help') || lowerMessage.includes('support')) return 'help_seeking';
    if (lowerMessage.includes('goal') || lowerMessage.includes('plan')) return 'goal_setting';
    if (lowerMessage.includes('grateful') || lowerMessage.includes('thank')) return 'gratitude';
    if (lowerMessage.includes('reflect') || lowerMessage.includes('think')) return 'reflection';
    if (lowerMessage.includes('motivate') || lowerMessage.includes('encourage')) return 'motivation';
    
    return 'general';
}

function generateFallbackResponse(message) {
    const responses = {
        help_seeking: "I'm here to help you. Can you tell me more about what you're going through?",
        goal_setting: "Setting goals is a great way to stay focused. What goal would you like to work on?",
        gratitude: "It's wonderful that you're practicing gratitude. What are you grateful for today?",
        reflection: "Self-reflection is so important for growth. What insights have you gained?",
        motivation: "I believe in you! What would help motivate you right now?",
        general: "I'm listening and I'm here for you. How are you feeling today?"
    };
    
    const intent = computeIntentFallback(message);
    return responses[intent] || responses.general;
}

function updateUI(messages) {
    const chatWindow = document.getElementById('chat-window');
    chatWindow.innerHTML = '';
    
    messages.forEach((msg, index) => {
        // User message
        const userDiv = document.createElement('div');
        userDiv.className = 'chat-msg user-msg';
        userDiv.innerHTML = `
            <div class="message-header">
                <strong>You</strong>
                <span class="timestamp">${formatTimestamp(msg.timestamp)}</span>
            </div>
            <div class="message-content">${msg.content}</div>
            <div class="message-analysis">
                ${msg.emotion ? `<span class="emotion-badge ${msg.emotion}">${msg.emotion}</span>` : ''}
                ${msg.mood !== undefined ? `<span class="mood-score">Mood: ${(msg.mood * 100).toFixed(0)}%</span>` : ''}
                ${msg.intent ? `<span class="intent-tag">${msg.intent}</span>` : ''}
            </div>
        `;
        chatWindow.appendChild(userDiv);
        
        // AI response
        if (msg.aiResponse) {
            const aiDiv = document.createElement('div');
            aiDiv.className = 'chat-msg ai-msg';
            aiDiv.innerHTML = `
                <div class="message-header">
                    <strong>MindMorph AI</strong>
                    <span class="ai-confidence">${msg.confidence ? `${(msg.confidence * 100).toFixed(0)}% confidence` : ''}</span>
                </div>
                <div class="message-content">${msg.aiResponse}</div>
                ${msg.source ? `<div class="ai-source">Source: ${msg.source}</div>` : ''}
            `;
            chatWindow.appendChild(aiDiv);
        }
    });
    
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

function formatTimestamp(timestamp) {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
}

function updateSessionStats(messages) {
    interactionCount = messages.length;
    moodSum = messages.reduce((sum, m) => sum + (m.mood || 0), 0);
    const avgMood = interactionCount ? (moodSum / interactionCount) : 0;
    progressPercent = Math.min(100, interactionCount * 10); // Example: 10% per message
    document.getElementById('mood-score').textContent = avgMood.toFixed(2);
    document.getElementById('interaction-count').textContent = interactionCount;
    document.getElementById('session-progress').textContent = progressPercent + '%';
}

function checkMilestones(messages) {
    let hit = [];
    const avgMood = interactionCount ? (moodSum / interactionCount) : 0;
    if (!milestonesHit.has('first-session') && interactionCount === 1) {
        hit.push('first-session');
    }
    if (!milestonesHit.has('mood-0.8') && avgMood >= 0.8) {
        hit.push('mood-0.8');
    }
    if (!milestonesHit.has('ten-messages') && interactionCount >= 10) {
        hit.push('ten-messages');
    }
    hit.forEach(milestone => {
        milestonesHit.add(milestone);
        saveMilestone(userId, milestone, { sessionId });
        showMilestoneNotification(milestone);
        // Optionally, trigger a motivational AI response
        if (milestone === 'first-session') {
            sendAIMessage("Good morning! Let's make today awesome!", 'motivation');
        } else if (milestone === 'mood-0.8') {
            sendAIMessage("You're in a great mood! Keep it up!", 'motivation');
        } else if (milestone === 'ten-messages') {
            sendAIMessage("10 messages! You're on a roll!", 'motivation');
        }
    });
}

function showMilestoneNotification(milestone) {
    const map = {
        'first-session': '🎉 First session of the day!',
        'mood-0.8': '😊 Mood ≥ 0.8!',
        'ten-messages': '💬 10+ messages today!'
    };
    const notif = document.createElement('div');
    notif.className = 'milestone-badge';
    notif.textContent = map[milestone] || milestone;
    document.getElementById('milestone-notifications').appendChild(notif);
    setTimeout(() => notif.remove(), 4000);
}

function sendAIMessage(response, intent) {
    // Append AI response to chat window (simulate AI reply)
    const chatWindow = document.getElementById('chat-window');
    const div = document.createElement('div');
    div.className = 'chat-msg ai';
    div.innerHTML = `<b>AI:</b> ${response} <br><small>Intent: ${intent}</small>`;
    chatWindow.appendChild(div);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function handleSendMessage() {
    const input = document.getElementById('message-input');
    const content = input.value.trim();
    if (!content) return;

    // Show loading state
    const sendButton = document.getElementById('send-button');
    const originalText = sendButton.innerHTML;
    sendButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    sendButton.disabled = true;

    try {
        // Get conversation history for context
        const conversationHistory = getRecentConversationHistory();
        
        // Analyze message with AI
        const analysis = await analyzeMessageWithAI(content, conversationHistory);
        
        // Save message with AI analysis
        await saveMessage({ 
            sessionId, 
            userId, 
            content, 
            mood: analysis.mood, 
            intent: analysis.intent,
            emotion: analysis.emotion,
            aiResponse: analysis.aiResponse,
            confidence: analysis.confidence,
            source: analysis.source
        });
        
        // Clear input
        input.value = '';
        
        // Show success feedback
        showMessageSentFeedback();
        
    } catch (error) {
        console.error('Error sending message:', error);
        showErrorFeedback('Failed to send message. Please try again.');
    } finally {
        // Reset button state
        sendButton.innerHTML = originalText;
        sendButton.disabled = false;
    }
}

function getRecentConversationHistory() {
    // Get recent messages from the chat window for context
    const chatWindow = document.getElementById('chat-window');
    const messages = chatWindow.querySelectorAll('.chat-msg');
    const history = [];
    
    // Get last 5 messages for context
    const recentMessages = Array.from(messages).slice(-5);
    recentMessages.forEach(msgElement => {
        const textContent = msgElement.textContent || msgElement.innerText;
        if (textContent && !textContent.includes('AI:')) {
            // Extract user message (remove mood info)
            const userMsg = textContent.split('Mood:')[0].replace(/^[^:]+:/, '').trim();
            if (userMsg) history.push(userMsg);
        }
    });
    
    return history;
}

function showMessageSentFeedback() {
    // Optional: Show brief success animation
    const input = document.getElementById('message-input');
    input.style.borderColor = '#10b981';
    setTimeout(() => {
        input.style.borderColor = '';
    }, 1000);
}

function showErrorFeedback(message) {
    // Show error message to user
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.style.cssText = `
        background: #fee2e2;
        border: 1px solid #fecaca;
        color: #dc2626;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
        text-align: center;
    `;
    errorDiv.textContent = message;
    
    const chatWindow = document.getElementById('chat-window');
    chatWindow.appendChild(errorDiv);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.parentNode.removeChild(errorDiv);
        }
    }, 5000);
}

function setupChat() {
    document.getElementById('send-button').addEventListener('click', handleSendMessage);
    document.getElementById('message-input').addEventListener('keydown', e => {
        if (e.key === 'Enter') handleSendMessage();
    });
}

function main() {
    ensureAuth();
    setupSignOutButtons();
    setupChat();
    // Wait for auth
    auth.onAuthStateChanged(user => {
        if (!user) return;
        userId = user.uid;
        // Use sessionId from localStorage or create new
        sessionId = localStorage.getItem('sessionId');
        const today = new Date().toISOString().slice(0, 10);
        if (!sessionId || !sessionId.startsWith('sess-' + today)) {
            sessionId = `sess-${today}-${Math.random().toString(36).slice(2, 8)}`;
            localStorage.setItem('sessionId', sessionId);
        }
        listenToSessionMessages(userId, sessionId, messages => {
            updateUI(messages);
            updateSessionStats(messages);
            checkMilestones(messages);
        });
        listenToMilestones(userId, milestones => {
            // Optionally show badges for new milestones
            // Already handled in checkMilestones for this session
        });
    });
}

main();
