// js/theme-init.js
// Unified theme initialization - Include this in all HTML files

(function() {
    'use strict';
    
    // Apply theme immediately to prevent flash of wrong theme
    function applyThemeImmediate() {
        const savedTheme = localStorage.getItem('mindmorph-theme') || 'dark';
        document.documentElement.setAttribute('data-theme', savedTheme);
        document.body.setAttribute('data-theme', savedTheme);
        
        // Add a class to indicate theme is being applied
        document.body.classList.add('theme-transitioning');
        
        // Remove the transitioning class after a short delay
        setTimeout(() => {
            document.body.classList.remove('theme-transitioning');
        }, 100);
    }
    
    // Apply theme as early as possible
    if (document.readyState === 'loading') {
        applyThemeImmediate();
        document.addEventListener('DOMContentLoaded', applyThemeImmediate);
    } else {
        applyThemeImmediate();
    }
    
    // Ensure theme consistency when page becomes visible
    document.addEventListener('visibilitychange', function() {
        if (!document.hidden) {
            applyThemeImmediate();
        }
    });
    
    // Add CSS to prevent theme flash
    const style = document.createElement('style');
    style.textContent = `
        .theme-transitioning * {
            transition: none !important;
        }
        
        /* Ensure theme variables are applied immediately */
        :root {
            color-scheme: dark;
        }
        
        [data-theme="light"] {
            color-scheme: light;
        }
        
        [data-theme="dark"] {
            color-scheme: dark;
        }
    `;
    document.head.appendChild(style);
    
})();