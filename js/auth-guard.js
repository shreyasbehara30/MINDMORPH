// Authentication Guard - Add this to protected pages
(function() {
    // Check if Firebase is loaded
    if (typeof firebase === 'undefined') {
        // If Firebase not available, try with ES modules
        import('https://www.gstatic.com/firebasejs/10.4.0/firebase-app.js')
            .then(({ initializeApp }) => {
                return import('https://www.gstatic.com/firebasejs/10.4.0/firebase-auth.js');
            })
            .then(({ getAuth, onAuthStateChanged }) => {
                const firebaseConfig = {
                    apiKey: "AIzaSyBamm7B3p8Q2GGTmJN1Xi05MOKCWGwGXB8",
                    authDomain: "mindmorph-3b65a.firebaseapp.com",
                    projectId: "mindmorph-3b65a",
                    storageBucket: "mindmorph-3b65a.firebasestorage.app",
                    messagingSenderId: "614124541435",
                    appId: "1:614124541435:web:a7ed3713ce17340528a75e",
                    measurementId: "G-E9WEL8X03P"
                };
                
                const app = initializeApp(firebaseConfig);
                const auth = getAuth(app);
                
                onAuthStateChanged(auth, (user) => {
                    if (!user) {
                        // User is not authenticated, redirect to landing page
                        window.location.href = 'index.html';
                    }
                });
            })
            .catch(() => {
                // If Firebase modules fail to load, redirect to index
                window.location.href = 'index.html';
            });
    }
})();