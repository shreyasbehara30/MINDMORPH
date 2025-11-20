// js/firestoreService.js
// Centralizes Firestore access and real-time listeners
import { getFirestore, collection, addDoc, doc, setDoc, getDoc, getDocs, onSnapshot, query, where, orderBy, serverTimestamp, updateDoc } from "https://www.gstatic.com/firebasejs/10.4.0/firebase-firestore.js";
import { getAuth } from "https://www.gstatic.com/firebasejs/10.4.0/firebase-auth.js";
import firebaseConfig from './firebase-config.js';
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.4.0/firebase-app.js";

const app = window.firebaseApp || initializeApp(firebaseConfig);
const db = getFirestore(app);
const auth = getAuth(app);

// Firestore structure:
// users/{user_id}/sessions/{session_id}/messages/{message_id}
// users/{user_id}/milestones/{milestone_id}

// Save a chat message with all metadata
async function saveMessage({ sessionId, userId, content, mood, intent, aiResponse }) {
    const sessionRef = doc(db, 'users', userId, 'sessions', sessionId);
    await setDoc(sessionRef, { startedAt: serverTimestamp() }, { merge: true });
    const msgData = {
        content,
        mood,
        intent,
        aiResponse,
        timestamp: serverTimestamp()
    };
    await addDoc(collection(sessionRef, 'messages'), msgData);
}

// Real-time listener for session messages
function listenToSessionMessages(userId, sessionId, callback) {
    const msgsRef = collection(db, 'users', userId, 'sessions', sessionId, 'messages');
    return onSnapshot(query(msgsRef, orderBy('timestamp')), snapshot => {
        const messages = snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() }));
        callback(messages);
    });
}

// Real-time listener for all sessions (for progress)
function listenToAllSessions(userId, callback) {
    const sessionsRef = collection(db, 'users', userId, 'sessions');
    return onSnapshot(sessionsRef, snapshot => {
        const sessions = snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() }));
        callback(sessions);
    });
}

// Real-time listener for milestones
function listenToMilestones(userId, callback) {
    const milestonesRef = collection(db, 'users', userId, 'milestones');
    return onSnapshot(milestonesRef, snapshot => {
        const milestones = snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() }));
        callback(milestones);
    });
}

// Save milestone
async function saveMilestone(userId, milestoneId, data) {
    const milestoneRef = doc(db, 'users', userId, 'milestones', milestoneId);
    await setDoc(milestoneRef, { ...data, achievedAt: serverTimestamp() }, { merge: true });
}

// Export for use in chat.js and progress.js
export {
    db,
    saveMessage,
    listenToSessionMessages,
    listenToAllSessions,
    listenToMilestones,
    saveMilestone
};
