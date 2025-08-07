# Phish Proof Extension Troubleshooting Guide

## Issue: Extension flags all sites as phishing

If your Phish Proof extension is incorrectly flagging all websites as phishing, follow these steps to diagnose and fix the issue.

### Step 1: Check Backend Server Status

1. **Start the backend server:**
   ```bash
   cd Phising/backend
   python app.py
   ```

2. **Verify the server is running:**
   - Open a web browser and go to: `http://127.0.0.1:5000/`
   - You should see a JSON response like:
   ```json
   {
     "status": "online",
     "message": "Phish Proof API is running",
     "version": "1.0.0"
   }
   ```

### Step 2: Test API Classification

1. **Test with a legitimate URL:**
   ```bash
   curl -X POST http://127.0.0.1:5000/classify \
     -H "Content-Type: application/json" \
     -d '{"url": "https://www.google.com"}'
   ```

2. **Expected response for legitimate sites:**
   ```json
   {
     "url": "https://www.google.com",
     "classification": "legitimate",
     "confidence": 1.0,
     "risk_level": "low"
   }
   ```

### Step 3: Check Extension Console

1. **Open Chrome Developer Tools:**
   - Right-click on the extension icon
   - Select "Inspect popup"
   - Go to the Console tab

2. **Look for error messages:**
   - CORS errors
   - Network connection errors
   - API response errors

### Step 4: Common Issues and Solutions

#### Issue 1: Backend Server Not Running
**Symptoms:** Extension shows error or flags everything as phishing
**Solution:** Start the backend server (Step 1)

#### Issue 2: CORS Errors
**Symptoms:** Console shows CORS policy errors
**Solution:** The backend CORS configuration has been updated. Restart the backend server.

#### Issue 3: Network Connection Issues
**Symptoms:** Extension can't reach localhost:5000
**Solution:** 
- Check if firewall is blocking the connection
- Verify the server is running on the correct port
- Try using `localhost` instead of `127.0.0.1`

#### Issue 4: Extension Not Updated
**Symptoms:** Old behavior persists
**Solution:**
- Go to `chrome://extensions/`
- Find Phish Proof extension
- Click the refresh/reload button
- Or disable and re-enable the extension

### Step 5: Use Diagnostic Tool

1. **Open the diagnostic page:**
   - Navigate to `Phising/extension/diagnostic.html` in your browser
   - This will test API connectivity and classification

2. **Run all tests:**
   - API Connection Test
   - URL Classification Test
   - Extension Status Check

### Step 6: Manual Testing

Test these URLs to verify correct classification:

**Should be classified as LEGITIMATE:**
- https://www.google.com
- https://www.github.com
- https://www.microsoft.com
- https://www.python.org

**Should be classified as PHISHING:**
- http://secure-paypal-verification.badsite.com
- https://amazon-security-update.suspicious.tk
- http://192.168.1.100/banking/login

### Step 7: Reset Extension

If issues persist:

1. **Clear extension data:**
   - Go to `chrome://extensions/`
   - Find Phish Proof
   - Click "Details"
   - Click "Clear data"

2. **Reinstall extension:**
   - Remove the extension
   - Load it again from the `Phising/extension/` folder

### Step 8: Check Model Status

Verify the ML model is working correctly:

```bash
cd Phising/backend
python test_model.py
```

This should show correct classifications for test URLs.

### Still Having Issues?

If you're still experiencing problems:

1. **Check the logs:**
   - Backend server console output
   - Browser developer console
   - Extension popup console

2. **Verify dependencies:**
   ```bash
   cd Phising/backend
   pip install -r requirements.txt
   ```

3. **Test with a fresh model:**
   ```bash
   cd Phising/backend
   python -c "from model.train_model import PhishingModelTrainer; trainer = PhishingModelTrainer(); df = trainer.create_sample_data(); trainer.train_model(df); trainer.save_model('model/model.pkl')"
   ```

### Contact Information

If none of these steps resolve the issue, please provide:
- Screenshots of error messages
- Console logs
- Steps to reproduce the issue
- Your operating system and Chrome version 