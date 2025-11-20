// js/theme.js
// Shared theme management utility

class ThemeManager {
    constructor() {
        this.currentTheme = this.getStoredTheme();
        this.init();
        
        // Auto-initialize when DOM is ready
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.initializeOnLoad());
        } else {
            this.initializeOnLoad();
        }
    }

    getStoredTheme() {
        return localStorage.getItem('mindmorph-theme') || 'dark';
    }

    init() {
        this.applyTheme(this.currentTheme);
        this.setupToggleButton();
        this.setupSystemThemeListener();
    }

    initializeOnLoad() {
        // Ensure theme is applied immediately on page load
        this.applyTheme(this.currentTheme);
        // Re-setup buttons in case they were added after initial load
        setTimeout(() => this.setupToggleButton(), 100);
    }

    applyTheme(theme) {
        document.body.setAttribute('data-theme', theme);
        this.currentTheme = theme;
        localStorage.setItem('mindmorph-theme', theme);
        this.updateToggleIcon();
        this.updateThemeSpecificElements();
    }

    toggleTheme() {
        const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
        this.applyTheme(newTheme);
        
        // Add transition effect
        document.body.style.transition = 'all 0.3s ease';
        setTimeout(() => {
            document.body.style.transition = '';
        }, 300);
    }

    updateToggleIcon() {
        const selectors = [
            '.theme-toggle',
            '#theme-toggle', 
            '#themeToggle',
            '[data-theme-toggle]'
        ];
        
        selectors.forEach(selector => {
            const buttons = document.querySelectorAll(selector);
            buttons.forEach(btn => {
                if (btn) {
                    this.updateButtonIcon(btn);
                }
            });
        });
    }

    updateThemeSpecificElements() {
        // Update any theme-specific elements like charts, icons, etc.
        const event = new CustomEvent('themeChanged', { 
            detail: { theme: this.currentTheme } 
        });
        document.dispatchEvent(event);
    }

    setupToggleButton() {
        // Find all possible theme toggle button selectors
        const selectors = [
            '.theme-toggle',
            '#theme-toggle',
            '#themeToggle',
            '[data-theme-toggle]',
            'button[title*="theme" i]',
            'button[title*="Toggle" i]'
        ];
        
        selectors.forEach(selector => {
            const buttons = document.querySelectorAll(selector);
            buttons.forEach(btn => {
                if (btn && !btn.hasAttribute('data-theme-listener')) {
                    btn.setAttribute('data-theme-listener', 'true');
                    btn.addEventListener('click', (e) => {
                        e.preventDefault();
                        this.toggleTheme();
                    });
                    // Update the button icon immediately
                    this.updateButtonIcon(btn);
                }
            });
        });
    }

    updateButtonIcon(button) {
        if (!button) return;
        
        const icon = button.querySelector('i');
        if (icon) {
            icon.className = this.currentTheme === 'light' ? 'fas fa-moon' : 'fas fa-sun';
        } else {
            // If no icon exists, add one
            button.innerHTML = `<i class="${this.currentTheme === 'light' ? 'fas fa-moon' : 'fas fa-sun'}"></i>`;
        }
    }

    setupSystemThemeListener() {
        // Listen for system theme changes
        if (window.matchMedia) {
            const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
            mediaQuery.addEventListener('change', (e) => {
                // Only auto-switch if user hasn't manually set a preference
                if (!localStorage.getItem('mindmorph-theme-manual')) {
                    this.applyTheme(e.matches ? 'dark' : 'light');
                }
            });
        }
    }

    setManualPreference() {
        localStorage.setItem('mindmorph-theme-manual', 'true');
    }

    // Force theme consistency across the entire application
    forceThemeConsistency() {
        // Remove data-theme from html and body first
        document.documentElement.removeAttribute('data-theme');
        document.body.removeAttribute('data-theme');
        
        // Apply theme to both html and body for maximum compatibility
        document.documentElement.setAttribute('data-theme', this.currentTheme);
        document.body.setAttribute('data-theme', this.currentTheme);
        
        // Force immediate style recalculation
        document.body.offsetHeight;
        
        // Update all toggle buttons
        this.updateToggleIcon();
        
        // Dispatch theme change event
        this.updateThemeSpecificElements();
    }
}

// Initialize theme manager immediately
if (typeof window !== 'undefined') {
    // Apply theme as early as possible to prevent flash
    const savedTheme = localStorage.getItem('mindmorph-theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    document.body.setAttribute('data-theme', savedTheme);
    
    // Create global theme manager instance
    window.themeManager = new ThemeManager();
    
    // Force consistency on every page load
    window.addEventListener('load', () => {
        if (window.themeManager) {
            window.themeManager.forceThemeConsistency();
        }
    });
}

// Export for modules
export default window.themeManager;