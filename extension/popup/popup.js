// Phish Proof Popup JavaScript
console.log('Phish Proof: Popup script loaded');

document.addEventListener('DOMContentLoaded', function() {
    // DOM elements
    const statusDot = document.getElementById('status-dot');
    const statusText = document.getElementById('status-text');
    const urlDisplay = document.getElementById('url-display');
    const classification = document.getElementById('classification');
    const confidence = document.getElementById('confidence');
    const recheckBtn = document.getElementById('recheck-btn');
    const feedbackBtn = document.getElementById('feedback-btn');
    const extensionToggle = document.getElementById('extension-toggle');
    const notificationsToggle = document.getElementById('notifications-toggle');
    const feedbackModal = document.getElementById('feedback-modal');
    const closeFeedbackModal = document.getElementById('close-modal');
    const cancelFeedback = document.getElementById('cancel-feedback');
    const submitFeedback = document.getElementById('submit-feedback');
    const protectedCount = document.getElementById('protected-count');

    // State
    let currentPageStatus = null;
    let currentSettings = {};

    // Initialize popup
    init();

    async function init() {
        console.log('Initializing popup...');
        
        // Load settings
        await loadSettings();
        
        // Get current page status
        await loadCurrentPageStatus();
        
        // Setup event listeners
        setupEventListeners();
        
        // Update UI
        updateUI();
    }

    async function loadSettings() {
        try {
            const settings = await chrome.storage.sync.get([
                'enabled', 
                'showNotifications', 
                'protectedSitesCount'
            ]);
            
            currentSettings = {
                enabled: settings.enabled !== false, // default to true
                showNotifications: settings.showNotifications !== false, // default to true
                protectedSitesCount: settings.protectedSitesCount || 0
            };
            
            console.log('Settings loaded:', currentSettings);
        } catch (error) {
            console.error('Error loading settings:', error);
            currentSettings = {
                enabled: true,
                showNotifications: true,
                protectedSitesCount: 0
            };
        }
    }

    async function loadCurrentPageStatus() {
        try {
            // Get current tab status from background script
            const response = await sendMessageToBackground('getTabStatus');
            
            if (response.success && response.status) {
                currentPageStatus = response.status;
                console.log('Current page status:', currentPageStatus);
            } else {
                console.log('No status available for current page');
                currentPageStatus = null;
            }
        } catch (error) {
            console.error('Error loading page status:', error);
            currentPageStatus = null;
        }
    }

    function setupEventListeners() {
        // Recheck button
        recheckBtn.addEventListener('click', async () => {
            console.log('Recheck button clicked');
            await recheckCurrentPage();
        });

        // Feedback button
        feedbackBtn.addEventListener('click', () => {
            console.log('Feedback button clicked');
            showFeedbackModal();
        });

        // Extension toggle
        extensionToggle.addEventListener('change', async (e) => {
            const enabled = e.target.checked;
            console.log('Extension toggle changed:', enabled);
            await toggleExtension(enabled);
        });

        // Notifications toggle
        notificationsToggle.addEventListener('change', async (e) => {
            const enabled = e.target.checked;
            console.log('Notifications toggle changed:', enabled);
            await toggleNotifications(enabled);
        });

        // Modal controls
        closeFeedbackModal.addEventListener('click', hideFeedbackModal);
        cancelFeedback.addEventListener('click', hideFeedbackModal);
        submitFeedback.addEventListener('click', handleSubmitFeedback);

        // Close modal when clicking outside
        feedbackModal.addEventListener('click', (e) => {
            if (e.target === feedbackModal) {
                hideFeedbackModal();
            }
        });
    }

    function updateUI() {
        // Update toggles
        extensionToggle.checked = currentSettings.enabled;
        notificationsToggle.checked = currentSettings.showNotifications;
        
        // Update protected sites count
        protectedCount.textContent = currentSettings.protectedSitesCount;

        // Update page status
        if (currentPageStatus) {
            updatePageStatus(currentPageStatus);
        } else {
            // Show loading/unknown state
            updatePageStatus({
                url: 'Loading...',
                classification: 'unknown',
                confidence: 0
            });
        }
    }

    function updatePageStatus(status) {
        console.log('Updating page status UI:', status);

        // Update URL display
        if (status.url) {
            const shortUrl = status.url.length > 50 
                ? status.url.substring(0, 47) + '...' 
                : status.url;
            urlDisplay.textContent = shortUrl;
            urlDisplay.title = status.url;
        }

        // Update status indicator
        const classificationText = status.classification || 'unknown';
        statusText.textContent = getStatusText(classificationText);
        
        // Update status dot
        statusDot.className = 'status-dot ' + getStatusClass(classificationText);
        
        // Update classification display
        classification.textContent = classificationText.charAt(0).toUpperCase() + classificationText.slice(1);
        classification.className = 'classification ' + classificationText;
        
        // Update URL display styling
        urlDisplay.className = 'url-display' + (classificationText === 'phishing' ? ' phishing' : '');
        
        // Update confidence
        if (status.confidence !== undefined) {
            const confidencePercent = Math.round(status.confidence * 100);
            confidence.textContent = `${confidencePercent}% confidence`;
        } else {
            confidence.textContent = '';
        }

        // Enable/disable feedback button
        feedbackBtn.disabled = !status.url || status.classification === 'unknown';
    }

    function getStatusText(classification) {
        switch (classification) {
            case 'legitimate':
                return 'Safe';
            case 'phishing':
                return 'Danger';
            case 'error':
                return 'Error';
            default:
                return 'Checking...';
        }
    }

    function getStatusClass(classification) {
        switch (classification) {
            case 'legitimate':
                return 'safe';
            case 'phishing':
                return 'danger';
            case 'error':
                return 'error';
            default:
                return 'warning';
        }
    }

    async function recheckCurrentPage() {
        try {
            recheckBtn.disabled = true;
            recheckBtn.textContent = 'Checking...';
            
            statusText.textContent = 'Checking...';
            statusDot.className = 'status-dot warning';
            
            const response = await sendMessageToBackground('checkCurrentUrl');
            
            if (response.success && response.status) {
                currentPageStatus = response.status;
                updatePageStatus(currentPageStatus);
                
                // Update protected sites count
                currentSettings.protectedSitesCount++;
                await chrome.storage.sync.set({ 
                    protectedSitesCount: currentSettings.protectedSitesCount 
                });
                updateUI();
            } else {
                throw new Error(response.error || 'Failed to check URL');
            }
        } catch (error) {
            console.error('Error rechecking page:', error);
            statusText.textContent = 'Error';
            statusDot.className = 'status-dot error';
        } finally {
            recheckBtn.disabled = false;
            recheckBtn.innerHTML = '<span class="icon">🔄</span>Recheck Page';
        }
    }

    async function toggleExtension(enabled) {
        try {
            const response = await sendMessageToBackground('toggleExtension', { enabled });
            
            if (response.success) {
                currentSettings.enabled = enabled;
                await chrome.storage.sync.set({ enabled });
                
                // Update UI based on state
                if (enabled) {
                    statusText.textContent = 'Active';
                    statusDot.className = 'status-dot safe';
                } else {
                    statusText.textContent = 'Disabled';
                    statusDot.className = 'status-dot error';
                }
            } else {
                throw new Error(response.error || 'Failed to toggle extension');
            }
        } catch (error) {
            console.error('Error toggling extension:', error);
            // Revert toggle state
            extensionToggle.checked = !enabled;
        }
    }

    async function toggleNotifications(enabled) {
        try {
            currentSettings.showNotifications = enabled;
            await chrome.storage.sync.set({ showNotifications: enabled });
            console.log('Notifications toggled:', enabled);
        } catch (error) {
            console.error('Error toggling notifications:', error);
            // Revert toggle state
            notificationsToggle.checked = !enabled;
        }
    }

    function showFeedbackModal() {
        if (!currentPageStatus || !currentPageStatus.url) {
            console.warn('No page status available for feedback');
            return;
        }
        
        feedbackModal.style.display = 'flex';
        
        // Clear previous selections
        const radioButtons = feedbackModal.querySelectorAll('input[name="user-classification"]');
        radioButtons.forEach(radio => radio.checked = false);
        document.getElementById('feedback-comment').value = '';
    }

    function hideFeedbackModal() {
        feedbackModal.style.display = 'none';
    }

    async function handleSubmitFeedback() {
        try {
            const selectedClassification = feedbackModal.querySelector('input[name="user-classification"]:checked');
            
            if (!selectedClassification) {
                alert('Please select a classification');
                return;
            }

            const feedbackData = {
                url: currentPageStatus.url,
                predicted_classification: currentPageStatus.classification,
                user_classification: selectedClassification.value,
                comment: document.getElementById('feedback-comment').value,
                timestamp: new Date().toISOString()
            };

            submitFeedback.disabled = true;
            submitFeedback.textContent = 'Submitting...';

            const response = await sendMessageToBackground('submitFeedback', { data: feedbackData });

            if (response.success) {
                console.log('Feedback submitted successfully');
                hideFeedbackModal();
                
                // Show success message (you could add a toast notification here)
                setTimeout(() => {
                    alert('Thank you for your feedback!');
                }, 100);
            } else {
                throw new Error(response.error || 'Failed to submit feedback');
            }
        } catch (error) {
            console.error('Error submitting feedback:', error);
            alert('Failed to submit feedback. Please try again.');
        } finally {
            submitFeedback.disabled = false;
            submitFeedback.textContent = 'Submit Feedback';
        }
    }

    // Helper function to send messages to background script
    function sendMessageToBackground(action, data = {}) {
        return new Promise((resolve) => {
            chrome.runtime.sendMessage({ action, ...data }, (response) => {
                if (chrome.runtime.lastError) {
                    console.error('Runtime error:', chrome.runtime.lastError);
                    resolve({ success: false, error: chrome.runtime.lastError.message });
                } else {
                    resolve(response || { success: false, error: 'No response' });
                }
            });
        });
    }

    // Listen for background script updates
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
        console.log('Popup received message:', request);
        
        if (request.action === 'statusUpdate') {
            currentPageStatus = request.status;
            updatePageStatus(currentPageStatus);
        }
        
        sendResponse({ success: true });
    });
}); 