// js/progress.js
// Handles progress dashboard, daily aggregation, and real-time updates
import { auth, ensureAuth, setupSignOutButtons } from './auth.js';
import { listenToAllSessions, listenToMilestones } from './firestoreService.js';

let userId = null;

function aggregateDaily(sessions) {
    // Aggregate per day
    const daily = {};
    sessions.forEach(sess => {
        const date = (sess.startedAt && sess.startedAt.toDate) ? sess.startedAt.toDate().toISOString().slice(0, 10) : 'unknown';
        if (!daily[date]) daily[date] = { total: 0, moodSum: 0, sessions: 0 };
        daily[date].sessions += 1;
        if (sess.messages && Array.isArray(sess.messages)) {
            daily[date].total += sess.messages.length;
            daily[date].moodSum += sess.messages.reduce((sum, m) => sum + (m.mood || 0), 0);
        }
    });
    // Compute averages
    Object.keys(daily).forEach(date => {
        const d = daily[date];
        d.avgMood = d.total ? (d.moodSum / d.total) : 0;
    });
    return daily;
}

function renderDailySummary(daily) {
    // For demo: show today only
    const today = new Date().toISOString().slice(0, 10);
    const d = daily[today] || { total: 0, avgMood: 0, sessions: 0 };
    document.getElementById('total-messages-day').textContent = d.total;
    document.getElementById('average-mood-day').textContent = d.avgMood.toFixed(2);
    document.getElementById('sessions-day').textContent = d.sessions;
    // Optionally: render charts here
}

function renderMilestones(milestones) {
    const ul = document.getElementById('milestones-list');
    ul.innerHTML = '';
    milestones.forEach(m => {
        const li = document.createElement('li');
        li.textContent = `${m.id}: ${m.achievedAt ? m.achievedAt.toDate().toLocaleString() : ''}`;
        ul.appendChild(li);
    });
}

function main() {
    ensureAuth();
    setupSignOutButtons();
    auth.onAuthStateChanged(user => {
        if (!user) return;
        userId = user.uid;
        listenToAllSessions(userId, sessions => {
            // For each session, fetch its messages (not included in session doc)
            // For demo, we'll aggregate based on available session data
            const daily = aggregateDaily(sessions);
            renderDailySummary(daily);
        });
        listenToMilestones(userId, milestones => {
            renderMilestones(milestones);
        });
    });
}

main();
