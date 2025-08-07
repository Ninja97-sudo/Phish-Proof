// Phish Proof Background Service Worker
console.log('Phish Proof: Background script loaded');

// Configuration
const API_BASE_URL = 'http://127.0.0.1:5000';
const CHECK_DELAY = 1000; // Delay before checking URL (in milliseconds)

// State management
let isExtensionEnabled = true;
let currentTabStatus = new Map(); // tabId -> {url, classification, timestamp}

// Initialize extension
chrome.runtime.onInstalled.addListener(() => {
  console.log('Phish Proof: Extension installed');
  
  // Set default settings
  chrome.storage.sync.set({
    enabled: true,
    apiUrl: API_BASE_URL,
    showNotifications: true
  });
  
  // Set initial badge
  updateBadge('shield', '#4CAF50'); // Green shield for safe
});

// Monitor tab updates
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  // Only check when URL is complete and page is loading/complete
  if (changeInfo.status === 'complete' && tab.url && isValidUrl(tab.url)) {
    console.log(`Phish Proof: Checking URL in tab ${tabId}: ${tab.url}`);
    
    // Delay check to ensure page is ready
    setTimeout(() => {
      checkUrl(tab.url, tabId);
    }, CHECK_DELAY);
  }
});

// Monitor active tab changes
chrome.tabs.onActivated.addListener(async (activeInfo) => {
  const tab = await chrome.tabs.get(activeInfo.tabId);
  if (tab.url && isValidUrl(tab.url)) {
    // Update badge for current tab status
    const status = currentTabStatus.get(activeInfo.tabId);
    if (status) {
      updateBadgeForClassification(status.classification);
    } else {
      updateBadge('shield', '#4CAF50');
    }
  }
});

// Handle messages from popup and content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  console.log('Phish Proof: Received message:', request);
  
  switch (request.action) {
    case 'checkCurrentUrl':
      handleCheckCurrentUrl(sendResponse);
      return true; // Keep channel open for async response
      
    case 'toggleExtension':
      handleToggleExtension(request.enabled, sendResponse);
      return true;
      
    case 'submitFeedback':
      handleSubmitFeedback(request.data, sendResponse);
      return true;
      
    case 'getTabStatus':
      handleGetTabStatus(sendResponse);
      return true;
      
    default:
      sendResponse({error: 'Unknown action'});
  }
});

// Check if URL should be analyzed
function isValidUrl(url) {
  if (!url || !isExtensionEnabled) return false;
  
  // Skip chrome:// URLs, extension URLs, and local files
  const skipPatterns = [
    'chrome://',
    'chrome-extension://',
    'moz-extension://',
    'file://',
    'about:',
    'data:',
    'javascript:'
  ];
  
  // Skip if URL matches any skip pattern
  if (skipPatterns.some(pattern => url.startsWith(pattern))) {
    return false;
  }
  
  // Whitelist Google search pages and other trusted domains
  const trustedDomains = [
    'google.com',
    'google.co.uk',
    'google.ca',
    'google.com.au',
    'google.de',
    'google.fr',
    'google.it',
    'google.es',
    'google.nl',
    'google.se',
    'google.no',
    'google.dk',
    'google.fi',
    'google.pl',
    'google.ru',
    'google.co.jp',
    'google.co.kr',
    'google.com.hk',
    'google.com.sg',
    'google.com.my',
    'google.co.in',
    'google.com.br',
    'google.com.mx',
    'google.com.ar',
    'google.cl',
    'google.co.za',
    'google.ae',
    'google.co.il',
    'google.com.tr',
    'google.com.ua',
    'google.com.vn',
    'google.co.th',
    'google.com.ph',
    'google.co.id',
    'google.com.pk',
    'google.com.bd',
    'google.lk',
    'google.com.np',
    'google.com.kh',
    'google.com.la',
    'google.com.mm',
    'google.com.kw',
    'google.com.bh',
    'google.com.qa',
    'google.com.om',
    'google.com.jo',
    'google.com.eg',
    'google.com.sa',
    'google.com.ly',
    'google.com.tn',
    'google.com.dz',
    'google.com.ma',
    'google.co.ke',
    'google.co.ug',
    'google.co.tz',
    'google.co.zw',
    'google.co.bw',
    'google.co.na',
    'google.co.za',
    'google.com.ng',
    'google.co.gh',
    'google.co.ci',
    'google.co.sn',
    'google.co.ml',
    'google.co.bf',
    'google.co.ne',
    'google.co.td',
    'google.co.cm',
    'google.co.ao',
    'google.co.mz',
    'google.co.zm',
    'google.co.mw',
    'google.co.ls',
    'google.co.sz',
    'google.co.za',
    'google.com.et',
    'google.com.sd',
    'google.com.ss',
    'google.co.ke',
    'google.co.ug',
    'google.co.tz',
    'google.co.zw',
    'google.co.bw',
    'google.co.na',
    'google.co.za',
    'google.com.ng',
    'google.co.gh',
    'google.co.ci',
    'google.co.sn',
    'google.co.ml',
    'google.co.bf',
    'google.co.ne',
    'google.co.td',
    'google.co.cm',
    'google.co.ao',
    'google.co.mz',
    'google.co.zm',
    'google.co.mw',
    'google.co.ls',
    'google.co.sz',
    'google.co.za',
    'google.com.et',
    'google.com.sd',
    'google.com.ss'
  ];
  
  try {
    const urlObj = new URL(url);
    const hostname = urlObj.hostname.toLowerCase();
    
    // Check if it's a Google domain
    if (trustedDomains.some(domain => hostname === domain || hostname.endsWith('.' + domain))) {
      console.log(`Phish Proof: Skipping trusted Google domain: ${hostname}`);
      return false;
    }
    
    // Additional check for Google search patterns
    if (hostname.includes('google') && (urlObj.pathname === '/search' || urlObj.searchParams.has('q'))) {
      console.log(`Phish Proof: Skipping Google search page: ${url}`);
      return false;
    }
    
  } catch (error) {
    console.warn('Phish Proof: Error parsing URL for whitelist check:', error);
  }
  
  return true;
}

// Main URL checking function
async function checkUrl(url, tabId) {
  if (!isExtensionEnabled || !url) return;
  
  try {
    console.log(`Phish Proof: Analyzing URL: ${url}`);
    
    // Update badge to show checking
    updateBadge('...', '#FF9800'); // Orange while checking
    
    const response = await fetch(`${API_BASE_URL}/classify`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ url: url })
    });
    
    if (!response.ok) {
      const errorText = await response.text();
      console.error('Phish Proof: API request failed:', response.status, errorText);
      throw new Error(`API request failed: ${response.status} - ${errorText}`);
    }
    
    const result = await response.json();
    console.log('Phish Proof: Classification result:', result);
    
    // Validate the response
    if (!result.classification || !result.confidence) {
      throw new Error('Invalid API response format');
    }
    
    // Store result
    currentTabStatus.set(tabId, {
      url: url,
      classification: result.classification,
      confidence: result.confidence,
      riskLevel: result.risk_level,
      timestamp: Date.now()
    });
    
    // Update UI
    updateBadgeForClassification(result.classification);
    
    // Handle phishing detection
    if (result.classification === 'phishing') {
      await handlePhishingDetection(url, tabId, result);
    }
    
  } catch (error) {
    console.error('Phish Proof: Error checking URL:', error);
    updateBadge('!', '#FF9800'); // Orange exclamation for error (not red like phishing)
    
    // Store error state
    currentTabStatus.set(tabId, {
      url: url,
      classification: 'error',
      error: error.message,
      timestamp: Date.now()
    });
  }
}

// Handle phishing detection
async function handlePhishingDetection(url, tabId, result) {
  console.log(`Phish Proof: Phishing detected! URL: ${url}`);
  
  try {
    // Update badge to warning
    updateBadge('⚠', '#F44336'); // Red warning
    
    // Inject warning into the page
    await chrome.scripting.executeScript({
      target: { tabId: tabId },
      func: showPhishingWarning,
      args: [result]
    });
    
    // Show notification if enabled
    const settings = await chrome.storage.sync.get(['showNotifications']);
    if (settings.showNotifications) {
      chrome.notifications.create({
        type: 'basic',
        iconUrl: 'icons/shield-48.png',
        title: 'Phish Proof: Phishing Detected!',
        message: `This website may be dangerous. Confidence: ${(result.confidence * 100).toFixed(1)}%`
      });
    }
    
  } catch (error) {
    console.error('Phish Proof: Error handling phishing detection:', error);
  }
}

// Function to be injected into pages for showing warnings
function showPhishingWarning(result) {
  // Remove any existing warnings
  const existingWarning = document.getElementById('phish-proof-warning');
  if (existingWarning) {
    existingWarning.remove();
  }
  
  // Create warning overlay
  const warningDiv = document.createElement('div');
  warningDiv.id = 'phish-proof-warning';
  warningDiv.innerHTML = `
    <div style="
      position: fixed;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background: rgba(0, 0, 0, 0.8);
      z-index: 999999;
      display: flex;
      justify-content: center;
      align-items: center;
      font-family: Arial, sans-serif;
    ">
      <div style="
        background: white;
        padding: 30px;
        border-radius: 10px;
        max-width: 500px;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
      ">
        <div style="color: #F44336; font-size: 48px; margin-bottom: 20px;">⚠️</div>
        <h2 style="color: #F44336; margin: 0 0 15px 0;">Phishing Website Detected!</h2>
        <p style="margin: 15px 0; color: #333;">
          This website may be trying to steal your personal information.
          <br><strong>Confidence: ${(result.confidence * 100).toFixed(1)}%</strong>
        </p>
        <div style="margin-top: 25px;">
          <button id="go-back-btn" style="
            background: #4CAF50;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 5px;
            cursor: pointer;
            margin-right: 10px;
            font-size: 16px;
          ">Go Back to Safety</button>
          <button id="continue-anyway-btn" style="
            background: #757575;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
          ">Continue Anyway</button>
        </div>
        <p style="margin-top: 15px; font-size: 12px; color: #666;">
          Protected by Phish Proof Extension
        </p>
      </div>
    </div>
  `;
  
  document.body.appendChild(warningDiv);
  
  // Add event listeners
  document.getElementById('go-back-btn').addEventListener('click', () => {
    window.history.back();
  });
  
  document.getElementById('continue-anyway-btn').addEventListener('click', () => {
    warningDiv.remove();
  });
}

// Update extension badge
function updateBadge(text, color) {
  chrome.action.setBadgeText({ text: text });
  chrome.action.setBadgeBackgroundColor({ color: color });
}

function updateBadgeForClassification(classification) {
  switch (classification) {
    case 'legitimate':
      updateBadge('✓', '#4CAF50'); // Green check
      break;
    case 'phishing':
      updateBadge('⚠', '#F44336'); // Red warning
      break;
    case 'error':
      updateBadge('!', '#FF9800'); // Orange exclamation
      break;
    default:
      updateBadge('?', '#757575'); // Gray question
  }
}

// Message handlers
async function handleCheckCurrentUrl(sendResponse) {
  try {
    const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (activeTab && activeTab.url && isValidUrl(activeTab.url)) {
      await checkUrl(activeTab.url, activeTab.id);
      const status = currentTabStatus.get(activeTab.id);
      sendResponse({ success: true, status: status });
    } else {
      sendResponse({ success: false, error: 'No valid URL to check' });
    }
  } catch (error) {
    sendResponse({ success: false, error: error.message });
  }
}

async function handleToggleExtension(enabled, sendResponse) {
  isExtensionEnabled = enabled;
  await chrome.storage.sync.set({ enabled: enabled });
  updateBadge(enabled ? '✓' : 'OFF', enabled ? '#4CAF50' : '#757575');
  sendResponse({ success: true, enabled: enabled });
}

async function handleSubmitFeedback(feedbackData, sendResponse) {
  try {
    const response = await fetch(`${API_BASE_URL}/feedback`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(feedbackData)
    });
    
    const result = await response.json();
    sendResponse({ success: response.ok, result: result });
  } catch (error) {
    sendResponse({ success: false, error: error.message });
  }
}

async function handleGetTabStatus(sendResponse) {
  try {
    const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const status = activeTab ? currentTabStatus.get(activeTab.id) : null;
    sendResponse({ success: true, status: status, tabId: activeTab?.id });
  } catch (error) {
    sendResponse({ success: false, error: error.message });
  }
} 