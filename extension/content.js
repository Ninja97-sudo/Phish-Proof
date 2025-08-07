// Phish Proof Content Script
console.log('Phish Proof: Content script loaded');

// Content script for additional page monitoring and interaction
(function() {
    'use strict';
    
    // Track if we've already processed this page
    let pageProcessed = false;
    
    // Initialize content script
    function init() {
        if (pageProcessed) return;
        pageProcessed = true;
        
        console.log('Phish Proof: Initializing content script for:', window.location.href);
        
        // Monitor for dynamic URL changes (SPA navigation)
        monitorUrlChanges();
        
        // Check for suspicious elements on the page
        checkPageElements();
    }
    
    // Monitor URL changes for Single Page Applications
    function monitorUrlChanges() {
        let currentUrl = window.location.href;
        
        // Override pushState and replaceState to catch navigation
        const originalPushState = history.pushState;
        const originalReplaceState = history.replaceState;
        
        history.pushState = function(...args) {
            originalPushState.apply(history, args);
            handleUrlChange();
        };
        
        history.replaceState = function(...args) {
            originalReplaceState.apply(history, args);
            handleUrlChange();
        };
        
        // Listen for popstate events
        window.addEventListener('popstate', handleUrlChange);
        
        function handleUrlChange() {
            const newUrl = window.location.href;
            if (newUrl !== currentUrl) {
                currentUrl = newUrl;
                console.log('Phish Proof: URL changed to:', newUrl);
                
                // Notify background script of URL change
                chrome.runtime.sendMessage({
                    action: 'urlChanged',
                    url: newUrl
                });
            }
        }
    }
    
    // Check for suspicious elements on the page
    function checkPageElements() {
        // Look for suspicious forms (login forms on suspicious domains)
        const forms = document.querySelectorAll('form');
        const passwordInputs = document.querySelectorAll('input[type="password"]');
        const emailInputs = document.querySelectorAll('input[type="email"], input[name*="email"], input[id*="email"]');
        
        if (forms.length > 0 && (passwordInputs.length > 0 || emailInputs.length > 0)) {
            // This page has login forms - increase suspicion
            console.log('Phish Proof: Login form detected on page');
            
            chrome.runtime.sendMessage({
                action: 'loginFormDetected',
                url: window.location.href,
                formCount: forms.length,
                hasPasswordField: passwordInputs.length > 0,
                hasEmailField: emailInputs.length > 0
            });
        }
        
        // Check for suspicious links
        checkSuspiciousLinks();
    }
    
    // Check for suspicious links on the page
    function checkSuspiciousLinks() {
        const links = document.querySelectorAll('a[href]');
        const suspiciousLinks = [];
        
        links.forEach(link => {
            const href = link.href;
            if (isSuspiciousLink(href)) {
                suspiciousLinks.push(href);
                
                // Add visual indicator to suspicious links
                link.style.border = '2px solid #FF9800';
                link.style.borderRadius = '3px';
                link.title = 'Phish Proof: This link may be suspicious';
            }
        });
        
        if (suspiciousLinks.length > 0) {
            console.log('Phish Proof: Suspicious links found:', suspiciousLinks);
            chrome.runtime.sendMessage({
                action: 'suspiciousLinksFound',
                url: window.location.href,
                suspiciousLinks: suspiciousLinks
            });
        }
    }
    
    // Check if a link is suspicious
    function isSuspiciousLink(href) {
        if (!href) return false;
        
        const suspiciousPatterns = [
            /bit\.ly/,
            /tinyurl/,
            /t\.co/,
            /short\.link/,
            /ow\.ly/,
            /192\.168\./,
            /10\.\d+\.\d+\.\d+/,
            /172\.(1[6-9]|2[0-9]|3[0-1])\./,
            /\.(tk|ml|ga|cf)($|\/)/
        ];
        
        return suspiciousPatterns.some(pattern => pattern.test(href));
    }
    
    // Add warning banner for suspicious pages
    function addWarningBanner(message, type = 'warning') {
        // Remove existing banner
        const existingBanner = document.getElementById('phish-proof-banner');
        if (existingBanner) {
            existingBanner.remove();
        }
        
        const banner = document.createElement('div');
        banner.id = 'phish-proof-banner';
        banner.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            z-index: 999998;
            background: ${type === 'danger' ? '#F44336' : '#FF9800'};
            color: white;
            padding: 10px 20px;
            text-align: center;
            font-family: Arial, sans-serif;
            font-size: 14px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        `;
        
        banner.innerHTML = `
            <span>🛡️ Phish Proof: ${message}</span>
            <button id="dismiss-banner" style="
                background: none;
                border: none;
                color: white;
                margin-left: 15px;
                cursor: pointer;
                font-size: 16px;
            ">×</button>
        `;
        
        document.body.insertBefore(banner, document.body.firstChild);
        
        // Add dismiss functionality
        document.getElementById('dismiss-banner').addEventListener('click', () => {
            banner.remove();
        });
        
        // Auto-dismiss after 10 seconds
        setTimeout(() => {
            if (banner.parentNode) {
                banner.remove();
            }
        }, 10000);
    }
    
    // Listen for messages from background script
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
        console.log('Phish Proof: Content script received message:', request);
        
        switch (request.action) {
            case 'showWarningBanner':
                addWarningBanner(request.message, request.type);
                sendResponse({ success: true });
                break;
                
            case 'highlightSuspiciousElements':
                checkPageElements();
                sendResponse({ success: true });
                break;
                
            case 'getPageInfo':
                sendResponse({
                    url: window.location.href,
                    title: document.title,
                    hasLoginForm: document.querySelectorAll('input[type="password"]').length > 0,
                    linkCount: document.querySelectorAll('a[href]').length,
                    formCount: document.querySelectorAll('form').length
                });
                break;
                
            default:
                sendResponse({ error: 'Unknown action' });
        }
    });
    
    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})(); 