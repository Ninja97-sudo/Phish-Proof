# 🛡️ Phish Proof - Setup & Testing Guide

## 📋 Quick Start Guide

### 1. Backend Setup (Required First)

#### Prerequisites
- Python 3.8 or higher
- pip package manager

#### Setup Steps
```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Start the Flask API server
python app.py
```

The API will start on `http://127.0.0.1:5000` and will:
- Automatically train a sample ML model on first run
- Provide classification endpoints for the extension
- Display available endpoints and status

#### Verify Backend
Open your browser and go to `http://127.0.0.1:5000` - you should see:
```json
{
  "status": "online",
  "message": "Phish Proof API is running",
  "version": "1.0.0",
  "timestamp": "..."
}
```

### 2. Browser Extension Setup

#### Chrome/Chromium Installation
1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" (toggle in top-right corner)
3. Click "Load unpacked"
4. Select the `extension` folder from this project
5. The extension should now appear in your extensions list

#### Verify Extension Installation
- Look for the shield icon (🛡️) in your browser toolbar
- Click the icon to open the popup interface
- You should see "Phish Proof" with status indicators

### 3. Testing the System

#### Test Legitimate Website
1. Navigate to a known safe website (e.g., `https://www.google.com`)
2. The extension badge should show a green checkmark (✓)
3. Click the extension icon - it should show "Legitimate" classification

#### Test Phishing Detection
1. Navigate to a URL with suspicious patterns (the ML model looks for suspicious keywords, domains, etc.)
2. Example test URLs (these are safe but trigger detection):
   - `http://secure-paypal-verification.example.com` (if it exists)
   - Any URL with suspicious keywords like "account-suspended", "verify-now", etc.

#### Test Manual Recheck
1. On any webpage, click the extension icon
2. Click "Recheck Page" button
3. Watch the status update in real-time

#### Test Feedback System
1. Click the extension icon on any page
2. Click "Report Issue" button
3. Select a classification and submit feedback
4. Check the backend console for logged feedback

## 🔧 Development Testing

### Backend API Testing

#### Test Classification Endpoint
```bash
curl -X POST http://127.0.0.1:5000/classify \
  -H "Content-Type: application/json" \
  -d '{"url": "https://secure-banking-update.suspicious.tk"}'
```

Expected Response:
```json
{
  "url": "https://secure-banking-update.suspicious.tk",
  "classification": "phishing",
  "confidence": 0.85,
  "risk_level": "high",
  "timestamp": "..."
}
```

#### Test Feedback Endpoint
```bash
curl -X POST http://127.0.0.1:5000/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "predicted_classification": "legitimate",
    "user_classification": "phishing"
  }'
```

### Extension Testing Checklist

- [ ] Extension loads without errors (check console)
- [ ] Background script monitors tab changes
- [ ] Popup opens and displays current page status
- [ ] Manual recheck functionality works
- [ ] Settings toggles (enable/disable) work
- [ ] Feedback modal opens and submits data
- [ ] Content script detects suspicious links
- [ ] Phishing warning overlay appears for malicious sites

## 🐛 Troubleshooting

### Common Issues

#### "API not available" Error
- **Cause**: Backend server not running
- **Solution**: Start the Flask server with `python backend/app.py`
- **Check**: Verify server is running on `http://127.0.0.1:5000`

#### Extension Not Loading
- **Cause**: Missing permissions or manifest errors
- **Solution**: 
  1. Check browser console for errors
  2. Ensure all files are in the `extension` folder
  3. Verify manifest.json syntax
  4. Reload the extension in Chrome

#### No URL Classification
- **Cause**: Content script not running or API connection issues
- **Solution**:
  1. Check browser console for errors
  2. Verify backend is accessible
  3. Test API manually with curl
  4. Check network tab for failed requests

#### False Positives/Negatives
- **Cause**: Small training dataset with limited examples
- **Solution**:
  1. Use the feedback system to report issues
  2. Replace sample data in `train_model.py` with real phishing datasets
  3. Retrain model with more diverse data

### Debug Logs

#### Backend Logs
- Check the Flask server console for API request logs
- Look for model loading success/failure messages
- Monitor classification requests and results

#### Extension Logs
- Open browser DevTools (F12)
- Check Console tab for extension logs
- Background script logs: `chrome://extensions` → "Inspect views: background page"
- Popup logs: Right-click extension icon → "Inspect popup"

## 📊 Performance Optimization

### Backend Performance
- Model loads once on startup for faster predictions
- API responses cached where appropriate
- Lightweight feature extraction for speed

### Extension Performance
- Background script uses minimal resources
- Content scripts only run when needed
- UI updates only when status changes

## 🔒 Security Considerations

### Current Implementation
- No user data stored locally
- API communication over HTTP (development only)
- Stateless classification system
- No tracking or analytics

### Production Recommendations
- Use HTTPS for all API communication
- Implement API authentication
- Add rate limiting to prevent abuse
- Use proper domain validation
- Consider implementing CSP headers

## 📈 Next Steps

1. **Replace Sample Data**: Use real phishing/legitimate URL datasets
2. **Improve Model**: Add more sophisticated features and algorithms
3. **Production Deployment**: Deploy backend to cloud service (Heroku, AWS, etc.)
4. **Extension Store**: Package for Chrome Web Store publication
5. **Enhanced Features**: Add email scanning, advanced heuristics, etc.

## 💡 Tips for Testing

1. **Test with Real Data**: Replace the sample URLs in the training data with real datasets
2. **Monitor Performance**: Use browser DevTools to check performance impact
3. **Test Edge Cases**: Try URLs with different protocols, encoding, redirects
4. **Validate Security**: Ensure no sensitive data is leaked in logs or storage
5. **User Experience**: Test the warning flow and ensure it's not too intrusive

For more detailed information, see the project documentation in the `docs/` folder. 