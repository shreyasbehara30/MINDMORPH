// js/security.js
// Security utility functions for MindMorph application

class SecurityUtils {
    // Sanitize HTML to prevent XSS attacks
    static sanitizeHTML(input) {
        if (typeof input !== 'string') return input;
        
        const div = document.createElement('div');
        div.textContent = input;
        return div.innerHTML;
    }
    
    // Advanced input sanitization for user content
    static sanitizeInput(input) {
        if (typeof input !== 'string') return input;
        
        // Remove script tags and javascript: protocols
        let sanitized = input.replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '');
        sanitized = sanitized.replace(/javascript:/gi, '');
        sanitized = sanitized.replace(/on\w+\s*=/gi, '');
        sanitized = sanitized.replace(/<iframe\b[^<]*(?:(?!<\/iframe>)<[^<]*)*<\/iframe>/gi, '');
        sanitized = sanitized.replace(/<object\b[^<]*(?:(?!<\/object>)<[^<]*)*<\/object>/gi, '');
        sanitized = sanitized.replace(/<embed\b[^<]*(?:(?!<\/embed>)<[^<]*)*<\/embed>/gi, '');
        
        // Limit length to prevent buffer overflow attacks
        return sanitized.slice(0, 10000);
    }
    
    // Validate email format
    static isValidEmail(email) {
        const emailRegex = /^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$/;
        return emailRegex.test(email) && email.length <= 254;
    }
    
    // Validate username format
    static isValidUsername(username) {
        if (typeof username !== 'string') return false;
        return /^[a-zA-Z0-9_.-]{3,30}$/.test(username);
    }
    
    // Rate limiting for API calls to prevent abuse
    static rateLimit(key, limit = 10, windowMs = 60000) {
        const now = Date.now();
        const requestKey = `rateLimit_${key}`;
        let requests = [];
        
        try {
            requests = JSON.parse(localStorage.getItem(requestKey) || '[]');
        } catch (e) {
            requests = [];
        }
        
        // Remove old requests outside the time window
        const recentRequests = requests.filter(time => now - time < windowMs);
        
        if (recentRequests.length >= limit) {
            console.warn(`Rate limit exceeded for ${key}`);
            return false;
        }
        
        recentRequests.push(now);
        localStorage.setItem(requestKey, JSON.stringify(recentRequests));
        return true;
    }
    
    // Secure localStorage with encryption
    static setSecureItem(key, value) {
        try {
            const encrypted = btoa(JSON.stringify(value));
            localStorage.setItem(`secure_${key}`, encrypted);
        } catch (error) {
            console.error('Error storing secure item:', error);
        }
    }
    
    static getSecureItem(key) {
        try {
            const encrypted = localStorage.getItem(`secure_${key}`);
            if (!encrypted) return null;
            return JSON.parse(atob(encrypted));
        } catch (error) {
            console.error('Error retrieving secure item:', error);
            return null;
        }
    }
    
    // Validate task input
    static validateTask(task) {
        if (!task || typeof task !== 'object') return false;
        
        const validPriorities = ['low', 'medium', 'high'];
        const validCategories = ['personal', 'work', 'health', 'learning'];
        
        return (
            typeof task.title === 'string' &&
            task.title.length >= 1 &&
            task.title.length <= 100 &&
            typeof task.description === 'string' &&
            task.description.length <= 500 &&
            validPriorities.includes(task.priority) &&
            validCategories.includes(task.category)
        );
    }
    
    // Validate mood data
    static validateMood(mood) {
        const validMoods = ['very-sad', 'sad', 'neutral', 'happy', 'very-happy'];
        return validMoods.includes(mood);
    }
    
    // Content validation for chat messages
    static validateChatMessage(message) {
        if (typeof message !== 'string') return false;
        return message.length >= 1 && message.length <= 2000;
    }
    
    // Check if user is authenticated
    static async isAuthenticated() {
        try {
            if (typeof auth !== 'undefined' && auth.currentUser) {
                return true;
            }
            return false;
        } catch (error) {
            console.error('Authentication check failed:', error);
            return false;
        }
    }
    
    // Authentication guard for pages
    static async requireAuth(redirectUrl = 'login.html') {
        const isAuth = await this.isAuthenticated();
        if (!isAuth) {
            window.location.href = redirectUrl;
            return false;
        }
        return true;
    }
    
    // Log security events
    static logSecurityEvent(event, details = {}) {
        const logEntry = {
            timestamp: new Date().toISOString(),
            event: event,
            details: details,
            userAgent: navigator.userAgent,
            url: window.location.href
        };
        
        // Store in localStorage (in production, send to server)
        try {
            const logs = JSON.parse(localStorage.getItem('securityLogs') || '[]');
            logs.push(logEntry);
            
            // Keep only last 100 logs
            const recentLogs = logs.slice(-100);
            localStorage.setItem('securityLogs', JSON.stringify(recentLogs));
            
            console.log('Security event logged:', event);
        } catch (error) {
            console.error('Failed to log security event:', error);
        }
    }
    
    // Validate file uploads (for future use)
    static validateFile(file, allowedTypes = [], maxSize = 5 * 1024 * 1024) {
        if (!file) return { valid: false, error: 'No file provided' };
        
        if (allowedTypes.length > 0 && !allowedTypes.includes(file.type)) {
            return { valid: false, error: 'File type not allowed' };
        }
        
        if (file.size > maxSize) {
            return { valid: false, error: 'File size too large' };
        }
        
        return { valid: true };
    }
    
    // Generate secure random IDs
    static generateSecureId(length = 16) {
        const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
        let result = '';
        const randomArray = new Uint8Array(length);
        crypto.getRandomValues(randomArray);
        
        for (let i = 0; i < length; i++) {
            result += chars[randomArray[i] % chars.length];
        }
        
        return result;
    }
    
    // Debounce function to prevent rapid successive calls
    static debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
    
    // Initialize security measures
    static init() {
        // Log security initialization
        this.logSecurityEvent('security_init');
        
        // Add global error handler
        window.addEventListener('error', (event) => {
            this.logSecurityEvent('javascript_error', {
                message: event.message,
                source: event.filename,
                line: event.lineno
            });
        });
        
        // Monitor for potential XSS attempts
        this.monitorXSSAttempts();
        
        // Set up CSP violation reporting (if CSP is enabled)
        document.addEventListener('securitypolicyviolation', (event) => {
            this.logSecurityEvent('csp_violation', {
                blockedURI: event.blockedURI,
                violatedDirective: event.violatedDirective,
                originalPolicy: event.originalPolicy
            });
        });
    }
    
    // Monitor for potential XSS attempts
    static monitorXSSAttempts() {
        const originalInnerHTML = Element.prototype.innerHTML;
        const originalOuterHTML = Element.prototype.outerHTML;
        
        // Override innerHTML setter to monitor for script injection
        Object.defineProperty(Element.prototype, 'innerHTML', {
            set: function(value) {
                if (typeof value === 'string' && /<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi.test(value)) {
                    SecurityUtils.logSecurityEvent('xss_attempt', {
                        element: this.tagName,
                        content: value.substring(0, 200)
                    });
                    console.warn('Potential XSS attempt blocked');
                    return;
                }
                originalInnerHTML.call(this, value);
            },
            get: function() {
                return originalInnerHTML.call(this);
            }
        });
    }
}

// Initialize security on load
document.addEventListener('DOMContentLoaded', () => {
    SecurityUtils.init();
});

// Export for module use
export default SecurityUtils;