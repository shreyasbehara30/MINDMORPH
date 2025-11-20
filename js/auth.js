// js/auth.js
// Handles Firebase Authentication (email/password or anonymous for demo)
import { getAuth, onAuthStateChanged, signInAnonymously, signOut } from "https://www.gstatic.com/firebasejs/10.4.0/firebase-auth.js";
import firebaseConfig from './firebase-config.js';
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.4.0/firebase-app.js";

const app = window.firebaseApp || initializeApp(firebaseConfig);
const auth = getAuth(app);

// Simple anonymous auth for demo. Replace with real auth for production.
function ensureAuth() {
    onAuthStateChanged(auth, user => {
        const statusEls = document.querySelectorAll('#auth-status');
        const signOutBtns = document.querySelectorAll('#sign-out-button, #sign-out-button-progress');
        if (user) {
            statusEls.forEach(el => el.textContent = `Signed in as: ${user.uid}`);
            signOutBtns.forEach(btn => btn.style.display = 'inline-block');
        } else {
            statusEls.forEach(el => el.textContent = 'Signing in...');
            signInAnonymously(auth).catch(console.error);
        }
    });
}

function setupSignOutButtons() {
    const signOutBtns = document.querySelectorAll('#sign-out-button, #sign-out-button-progress');
    signOutBtns.forEach(btn => {
        btn.addEventListener('click', () => signOut(auth));
    });
}

export { auth, ensureAuth, setupSignOutButtons };
