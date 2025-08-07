# Phish Proof Feedback System Guide

## Overview

The Phish Proof extension collects user feedback when users disagree with the model's classification of a URL. This feedback is stored locally and can be accessed through various methods.

## Where Feedback Goes

### Storage Location
- **File**: `Phising/backend/feedback.json`
- **Format**: JSON file containing all feedback entries
- **Structure**: Each feedback entry includes URL, predicted classification, user classification, comments, and timestamp

### Feedback Data Structure
```json
{
  "id": "fb_20241204_143022",
  "url": "https://example.com",
  "predicted": "legitimate",
  "actual": "phishing",
  "comment": "This site looks suspicious",
  "timestamp": "2024-12-04T14:30:22.123456",
  "user_agent": "Chrome Extension"
}
```

## How to Access Feedback

### Method 1: Web Dashboard (Recommended)

1. **Start the backend server:**
   ```bash
   cd Phising/backend
   python app.py
   ```

2. **Open the dashboard in your browser:**
   ```
   http://127.0.0.1:5000/feedback_dashboard.html
   ```

3. **Features available:**
   - View all feedback entries in a table
   - See statistics (total feedback, accuracy, etc.)
   - Delete individual feedback entries
   - Real-time refresh

### Method 2: API Endpoints

#### Get All Feedback
```bash
curl http://127.0.0.1:5000/feedback
```

#### Get Feedback Statistics
```bash
curl http://127.0.0.1:5000/feedback/stats
```

#### Get Specific Feedback by ID
```bash
curl http://127.0.0.1:5000/feedback/fb_20241204_143022
```

#### Delete Specific Feedback
```bash
curl -X DELETE http://127.0.0.1:5000/feedback/fb_20241204_143022
```

#### Clear All Feedback
```bash
curl -X DELETE http://127.0.0.1:5000/feedback/clear
```

### Method 3: Direct File Access

You can directly view the feedback file:
```bash
cd Phising/backend
cat feedback.json
```

Or open it in a text editor:
```bash
notepad feedback.json  # Windows
nano feedback.json     # Linux/Mac
```

### Method 4: Python Script

Use the provided test script to interact with feedback:
```bash
cd Phising/backend
python test_feedback.py
```

## Feedback Statistics

The system tracks:
- **Total Feedback**: Number of feedback entries received
- **Correct Predictions**: When user agrees with model
- **Incorrect Predictions**: When user disagrees with model
- **Accuracy**: Percentage of correct predictions

## How Users Submit Feedback

1. **Through the Extension:**
   - Users click the extension icon
   - Click "Submit Feedback" button
   - Select whether the classification was correct
   - Add optional comments
   - Submit

2. **Feedback Flow:**
   ```
   Extension → Background Script → API → Storage
   ```

## Managing Feedback

### Viewing Feedback
- Use the web dashboard for the best experience
- API endpoints for programmatic access
- Direct file access for debugging

### Deleting Feedback
- Individual entries: Use dashboard or API
- All feedback: Use API endpoint (use with caution)

### Backup Feedback
```bash
cp Phising/backend/feedback.json feedback_backup.json
```

## Troubleshooting

### No Feedback Appearing
1. Check if the backend server is running
2. Verify the feedback.json file exists
3. Check server logs for errors

### Dashboard Not Loading
1. Ensure the server is running on port 5000
2. Check if feedback_dashboard.html exists
3. Clear browser cache

### API Errors
1. Check server logs
2. Verify endpoint URLs
3. Ensure proper JSON format

## Future Enhancements

Potential improvements:
- Database storage instead of file-based
- Email notifications for new feedback
- Export feedback to CSV/Excel
- Feedback analytics and trends
- Integration with model retraining

## Security Considerations

- Feedback is stored locally (not sent to external servers)
- No personal information is collected
- URLs are stored as provided by users
- Consider implementing authentication for dashboard access in production

## Example Usage

### Submit Feedback via API
```bash
curl -X POST http://127.0.0.1:5000/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "predicted_classification": "legitimate",
    "user_classification": "phishing",
    "comment": "This site looks suspicious"
  }'
```

### Get Feedback Statistics
```bash
curl http://127.0.0.1:5000/feedback/stats
```

Response:
```json
{
  "total_feedback": 15,
  "correct_predictions": 12,
  "incorrect_predictions": 3,
  "accuracy": 80.0
}
``` 