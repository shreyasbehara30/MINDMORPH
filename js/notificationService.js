// js/notificationService.js
// Email notification service for MindMorph

class NotificationService {
    constructor() {
        this.emailServiceUrl = 'https://api.emailjs.com/api/v1.0/email/send';
        this.serviceId = 'service_mindmorph'; // Replace with actual EmailJS service ID
        this.templateId = 'template_mindmorph'; // Replace with actual EmailJS template ID
        this.publicKey = 'your_emailjs_public_key'; // Replace with actual EmailJS public key
        this.init();
    }

    init() {
        // Initialize EmailJS (if using EmailJS service)
        if (typeof emailjs !== 'undefined') {
            emailjs.init(this.publicKey);
        }
        
        // Check for permission to send notifications
        this.requestNotificationPermission();
        
        // Setup daily reminder scheduler
        this.setupDailyReminders();
    }

    async requestNotificationPermission() {
        if ('Notification' in window) {
            const permission = await Notification.requestPermission();
            if (permission === 'granted') {
                console.log('Notification permission granted');
                return true;
            } else {
                console.log('Notification permission denied');
                return false;
            }
        }
        return false;
    }

    // Send browser notification
    showBrowserNotification(title, options = {}) {
        if ('Notification' in window && Notification.permission === 'granted') {
            const notification = new Notification(title, {
                icon: '/favicon.ico',
                badge: '/favicon.ico',
                ...options
            });

            notification.onclick = function() {
                window.focus();
                notification.close();
            };

            // Auto close after 5 seconds
            setTimeout(() => notification.close(), 5000);
        }
    }

    // Send email notification (using EmailJS or backend service)
    async sendEmailNotification(userEmail, subject, message, templateData = {}) {
        try {
            // Using EmailJS for client-side email sending
            if (typeof emailjs !== 'undefined') {
                const templateParams = {
                    to_email: userEmail,
                    subject: subject,
                    message: message,
                    user_name: templateData.userName || 'User',
                    ...templateData
                };

                const response = await emailjs.send(
                    this.serviceId,
                    this.templateId,
                    templateParams
                );

                console.log('Email sent successfully:', response);
                return { success: true, response };
            } else {
                // Fallback to backend API or mock implementation
                return this.mockEmailSend(userEmail, subject, message);
            }
        } catch (error) {
            console.error('Email sending failed:', error);
            return { success: false, error };
        }
    }

    // Mock email sending (for demonstration)
    mockEmailSend(userEmail, subject, message) {
        console.log(`Mock Email Sent:
            To: ${userEmail}
            Subject: ${subject}
            Message: ${message}
        `);
        
        // Simulate API delay
        return new Promise(resolve => {
            setTimeout(() => {
                resolve({ success: true, message: 'Mock email sent successfully' });
            }, 1000);
        });
    }

    // Daily task reminder
    async sendDailyTaskReminder(userEmail, tasks = []) {
        const incompleteTasks = tasks.filter(task => !task.completed);
        
        if (incompleteTasks.length === 0) {
            return;
        }

        const subject = '🎯 Daily Task Reminder - MindMorph';
        const message = `
            Hello! Here are your pending tasks for today:
            
            ${incompleteTasks.map((task, index) => 
                `${index + 1}. ${task.title} (Priority: ${task.priority})`
            ).join('\n')}
            
            Complete your tasks to maintain your wellness journey!
            
            Best regards,
            MindMorph Team
        `;

        // Send both email and browser notification
        await this.sendEmailNotification(userEmail, subject, message, {
            userName: 'User',
            taskCount: incompleteTasks.length
        });

        this.showBrowserNotification('Daily Task Reminder', {
            body: `You have ${incompleteTasks.length} pending tasks today`,
            icon: '/favicon.ico'
        });
    }

    // Mood check reminder
    async sendMoodCheckReminder(userEmail) {
        const subject = '💙 Time for Your Daily Mood Check - MindMorph';
        const message = `
            Hi there!
            
            It's time for your daily mood check-in. Taking a moment to reflect on your feelings helps us provide better support for your wellness journey.
            
            Click here to update your mood: [Your App URL]
            
            Remember, every small step counts towards your mental wellness!
            
            Best regards,
            MindMorph Team
        `;

        await this.sendEmailNotification(userEmail, subject, message);
        
        this.showBrowserNotification('Mood Check Reminder', {
            body: 'Time to check in with your feelings today',
            icon: '/favicon.ico'
        });
    }

    // Achievement notification
    async sendAchievementNotification(userEmail, achievement) {
        const subject = '🏆 Achievement Unlocked - MindMorph';
        const message = `
            Congratulations! 🎉
            
            You've unlocked a new achievement: "${achievement.name}"
            
            ${achievement.description}
            
            Keep up the great work on your wellness journey!
            
            Best regards,
            MindMorph Team
        `;

        await this.sendEmailNotification(userEmail, subject, message, {
            achievementName: achievement.name,
            achievementDescription: achievement.description
        });

        this.showBrowserNotification('Achievement Unlocked!', {
            body: `You earned: ${achievement.name}`,
            icon: '/favicon.ico'
        });
    }

    // Setup daily reminders
    setupDailyReminders() {
        // Check if reminders are enabled
        const remindersEnabled = localStorage.getItem('remindersEnabled') !== 'false';
        if (!remindersEnabled) return;

        // Set up daily task reminder (9 AM)
        this.scheduleDaily(9, 0, () => {
            const userEmail = this.getUserEmail();
            const tasks = this.getTasks();
            if (userEmail) {
                this.sendDailyTaskReminder(userEmail, tasks);
            }
        });

        // Set up mood check reminder (7 PM)
        this.scheduleDaily(19, 0, () => {
            const userEmail = this.getUserEmail();
            if (userEmail) {
                this.sendMoodCheckReminder(userEmail);
            }
        });
    }

    // Schedule daily notifications
    scheduleDaily(hour, minute, callback) {
        const now = new Date();
        const scheduledTime = new Date();
        scheduledTime.setHours(hour, minute, 0, 0);

        // If the scheduled time has passed today, schedule for tomorrow
        if (scheduledTime <= now) {
            scheduledTime.setDate(scheduledTime.getDate() + 1);
        }

        const timeUntilScheduled = scheduledTime.getTime() - now.getTime();

        setTimeout(() => {
            callback();
            // Schedule the next occurrence (24 hours later)
            setInterval(callback, 24 * 60 * 60 * 1000);
        }, timeUntilScheduled);
    }

    // Get user email from authentication or local storage
    getUserEmail() {
        // Try to get from auth system first
        if (typeof auth !== 'undefined' && auth.currentUser) {
            return auth.currentUser.email;
        }
        
        // Fallback to localStorage
        return localStorage.getItem('userEmail') || null;
    }

    // Get tasks from local storage
    getTasks() {
        try {
            const tasks = localStorage.getItem('mindMorphTasks');
            return tasks ? JSON.parse(tasks) : [];
        } catch (error) {
            console.error('Error loading tasks:', error);
            return [];
        }
    }

    // Enable/disable reminders
    setRemindersEnabled(enabled) {
        localStorage.setItem('remindersEnabled', enabled.toString());
        if (enabled) {
            this.setupDailyReminders();
        }
    }

    // Test notification system
    async testNotifications(email) {
        console.log('Testing notification system...');
        
        // Test browser notification
        this.showBrowserNotification('Test Notification', {
            body: 'This is a test notification from MindMorph!',
            icon: '/favicon.ico'
        });

        // Test email notification
        if (email) {
            await this.sendEmailNotification(
                email,
                '🧪 Test Email - MindMorph',
                'This is a test email from your MindMorph notification system!'
            );
        }
    }
}

// Global notification service instance
window.notificationService = new NotificationService();

// Export for modules
export default window.notificationService;