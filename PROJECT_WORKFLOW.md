# 🛡️ Phish Proof Project - Complete Workflow

## 📋 Table of Contents
1. [System Architecture Overview](#system-architecture-overview)
2. [Startup Flow](#startup-flow)
3. [URL Classification Flow](#url-classification-flow)
4. [User Interaction Flow](#user-interaction-flow)
5. [Feedback & Learning Flow](#feedback--learning-flow)
6. [Auto-Retraining Flow](#auto-retraining-flow)
7. [Dashboard & Monitoring Flow](#dashboard--monitoring-flow)

---

## 🏗️ System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           PHISH PROOF ECOSYSTEM                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────────────┐  │
│  │   BROWSER       │    │   FLASK API     │    │   MACHINE LEARNING      │  │
│  │   EXTENSION     │◄──►│   SERVER        │◄──►│   MODEL                 │  │
│  │                 │    │                 │    │                         │  │
│  │ • Background    │    │ • REST API      │    │ • Feature Extractor     │  │
│  │ • Popup UI      │    │ • Model Loader  │    │ • Random Forest         │  │
│  │ • Content Script│    │ • Feedback      │    │ • Auto-Retrainer        │  │
│  │ • Warning Pages │    │ • Dashboard     │    │ • Data Storage          │  │
│  └─────────────────┘    └─────────────────┘    └─────────────────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Startup Flow

### 1. Flask API Server Startup
```mermaid
graph TD
    A[Start Flask App] --> B[Load Configuration]
    B --> C[Initialize Components]
    C --> D[Load ML Model]
    D --> E{Model Exists?}
    E -->|Yes| F[Load model.pkl]
    E -->|No| G[Train New Model]
    G --> H[Create Sample Data]
    H --> I[Extract Features]
    I --> J[Train Random Forest]
    J --> K[Save model.pkl]
    K --> L[Load Trained Model]
    F --> M[Initialize Feedback Storage]
    L --> M
    M --> N[Initialize Auto-Retrainer]
    N --> O[Start API Server]
    O --> P[Server Running on 127.0.0.1:5000]
```

### 2. Browser Extension Startup
```mermaid
graph TD
    A[Extension Installed] --> B[Background Script Loads]
    B --> C[Set Default Settings]
    C --> D[Initialize Badge to Green Shield]
    D --> E[Register Event Listeners]
    E --> F[Monitor Tab Updates]
    F --> G[Monitor Active Tab Changes]
    G --> H[Setup Message Handlers]
    H --> I[Extension Ready]
```

---

## 🔍 URL Classification Flow

### 1. User Visits Website
```mermaid
graph TD
    A[User Navigates to URL] --> B[Tab Update Event Triggered]
    B --> C{Valid URL?}
    C -->|No| D[Skip Check]
    C -->|Yes| E[Wait 1 Second Delay]
    E --> F[Extract URL from Tab]
    F --> G[Send to Flask API]
    G --> H[API Receives POST /classify]
    H --> I[Validate URL Format]
    I --> J[Extract Features]
    J --> K[Load ML Model]
    K --> L[Make Prediction]
    L --> M[Calculate Confidence]
    M --> N[Return Classification]
    N --> O[Background Script Receives Result]
    O --> P[Update Badge Color]
    P --> Q[Store Tab Status]
    Q --> R[Show Warning if Phishing]
```

### 2. Feature Extraction Process
```mermaid
graph TD
    A[URL Input] --> B[URLFeatureExtractor]
    B --> C[Basic Features]
    B --> D[Domain Features]
    B --> E[Character Features]
    B --> F[Suspicious Patterns]
    
    C --> C1[URL Length]
    C --> C2[Dot Count]
    C --> C3[Slash Count]
    C --> C4[Hyphen Count]
    C --> C5[Underscore Count]
    
    D --> D1[Domain Length]
    D --> D2[Subdomain Count]
    D --> D3[Has Subdomain]
    D --> D4[Domain Has Digits]
    D --> D5[Domain Has Hyphens]
    
    E --> E1[Special Characters]
    E --> E2[Digit Count]
    E --> E3[Letter Count]
    
    F --> F1[Suspicious Keywords]
    F --> F2[IP Address]
    F --> F3[Shortened URL]
    
    C1 --> G[Feature Vector]
    C2 --> G
    C3 --> G
    C4 --> G
    C5 --> G
    D1 --> G
    D2 --> G
    D3 --> G
    D4 --> G
    D5 --> G
    E1 --> G
    E2 --> G
    E3 --> G
    F1 --> G
    F2 --> G
    F3 --> G
    
    G --> H[18 Features Total]
    H --> I[ML Model Prediction]
```

### 3. Classification Response
```mermaid
graph TD
    A[ML Model Prediction] --> B{Classification}
    B -->|Legitimate| C[Confidence Score]
    B -->|Phishing| D[Confidence Score]
    
    C --> E[Risk Level: Low]
    D --> F{Confidence}
    F -->|≥0.8| G[Risk Level: High]
    F -->|≥0.6| H[Risk Level: Medium]
    F -->|<0.6| I[Risk Level: Low]
    
    E --> J[Return JSON Response]
    G --> J
    H --> J
    I --> J
    
    J --> K[Background Script Processes]
    K --> L[Update Extension Badge]
    L --> M[Store in Tab Status Map]
```

---

## 👤 User Interaction Flow

### 1. Popup Interface
```mermaid
graph TD
    A[User Clicks Extension Icon] --> B[Popup Opens]
    B --> C[Load Current Settings]
    C --> D[Get Current Tab Status]
    D --> E[Display URL & Classification]
    E --> F[Show Confidence Score]
    F --> G[Update Status Indicators]
    
    G --> H{User Actions}
    H -->|Recheck| I[Send Recheck Request]
    H -->|Submit Feedback| J[Open Feedback Modal]
    H -->|Toggle Extension| K[Enable/Disable Extension]
    H -->|View Dashboard| L[Open Dashboard]
    
    I --> M[Background Script Rechecks]
    M --> N[Update Popup Display]
    
    J --> O[User Enters Feedback]
    O --> P[Submit to API]
    P --> Q[Store in Feedback System]
    
    K --> R[Update Extension State]
    L --> S[Open Dashboard in New Tab]
```

### 2. Feedback Submission
```mermaid
graph TD
    A[User Submits Feedback] --> B[Popup Sends to Background]
    B --> C[Background Sends to API]
    C --> D[API Receives POST /feedback]
    D --> E[Validate Feedback Data]
    E --> F[Store in feedback.json]
    F --> G[Update Feedback Statistics]
    G --> H[Return Success Response]
    H --> I[Popup Shows Success Message]
    I --> J[Close Feedback Modal]
    J --> K[Feedback Available for Retraining]
```

---

## 🔄 Feedback & Learning Flow

### 1. Feedback Storage
```mermaid
graph TD
    A[Feedback Received] --> B[FeedbackStorage Class]
    B --> C[Validate Feedback Data]
    C --> D[Generate Unique ID]
    D --> E[Add Timestamp]
    E --> F[Store in feedback.json]
    F --> G[Update Statistics]
    G --> H[Return Success]
    
    H --> I[Auto-Retrainer Checks]
    I --> J{Should Retrain?}
    J -->|Yes| K[Trigger Retraining]
    J -->|No| L[Continue Monitoring]
```

### 2. Feedback Data Structure
```json
{
  "feedback_id": "uuid",
  "url": "https://example.com",
  "predicted": "phishing",
  "actual": "legitimate",
  "confidence": 0.85,
  "user_comment": "This is actually safe",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

---

## 🤖 Auto-Retraining Flow

### 1. Retraining Decision
```mermaid
graph TD
    A[Auto-Retrainer Checks] --> B[Get All Feedback]
    B --> C{Enough Feedback?}
    C -->|No| D[Continue Monitoring]
    C -->|Yes| E{Incorrect Predictions?}
    E -->|No| D
    E -->|Yes| F{Microsoft URLs Incorrect?}
    F -->|Yes| G[Force Retrain]
    F -->|No| H[Check Other Conditions]
    H --> I[Decide to Retrain]
    
    G --> J[Prepare Training Data]
    I --> J
    J --> K[Combine Original + Feedback Data]
    K --> L[Remove Duplicates]
    L --> M[Train New Model]
    M --> N[Save New Model]
    N --> O[Reload Model in API]
    O --> P[Update Statistics]
```

### 2. Training Data Preparation
```mermaid
graph TD
    A[Prepare Training Data] --> B[Load All Feedback]
    B --> C[Extract Features from Feedback URLs]
    C --> D[Create Feedback Dataset]
    D --> E[Load Original Training Data]
    E --> F[Combine Datasets]
    F --> G[Remove URL Duplicates]
    G --> H[Balance Classes]
    H --> I[Split Train/Test]
    I --> J[Train Random Forest]
    J --> K[Evaluate Performance]
    K --> L[Save Improved Model]
```

---

## 📊 Dashboard & Monitoring Flow

### 1. Dashboard Access
```mermaid
graph TD
    A[User Accesses Dashboard] --> B[API Serves HTML]
    B --> C[Load Dashboard Interface]
    C --> D[Fetch Statistics]
    D --> E[Display API Stats]
    E --> F[Show Feedback Data]
    F --> G[Display Model Performance]
    G --> H[Show Retraining Status]
    H --> I[Interactive Charts & Tables]
```

### 2. Available Dashboards
- **Feedback Dashboard**: `/feedback_dashboard.html`
  - View all feedback submissions
  - Filter by classification
  - Export feedback data
  - Delete individual feedback

- **Enhanced Dashboard**: `/enhanced_dashboard.html`
  - API usage statistics
  - Model performance metrics
  - Retraining history
  - System health status

### 3. API Statistics
```mermaid
graph TD
    A[Statistics Request] --> B[API Collects Data]
    B --> C[Total Requests Count]
    B --> D[Successful Classifications]
    B --> E[Error Count]
    B --> F[Average Response Time]
    B --> G[Model Load Status]
    B --> H[Feedback Count]
    B --> I[Last Retraining Date]
    
    C --> J[Return JSON Statistics]
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

---

## 🔧 Technical Components

### 1. Backend Components
- **Flask App** (`app.py`): Main API server with 10+ endpoints
- **Feature Extractor** (`feature_extractor.py`): Extracts 18 features from URLs
- **Model Trainer** (`train_model.py`): Trains Random Forest classifier
- **Auto-Retrainer** (`auto_retrain.py`): Manages model retraining
- **Feedback Storage** (`feedback_storage.py`): Manages user feedback
- **Configuration** (`config.py`): Application settings

### 2. Extension Components
- **Background Script** (`background.js`): Service worker for URL monitoring
- **Popup Interface** (`popup/`): User interface for extension
- **Content Script** (`content.js`): Page interaction capabilities
- **Manifest** (`manifest.json`): Extension configuration
- **Icons** (`icons/`): Extension branding

### 3. Data Files
- **Model Files**: `model.pkl`, `phishing_model.pkl`
- **Feedback Storage**: `feedback.json`
- **Training Data**: `test_dataset.csv`, `full_dataset_backup.csv`
- **HTML Dashboards**: `feedback_dashboard.html`, `enhanced_dashboard.html`

---

## 🚦 Error Handling & Recovery

### 1. API Error Handling
- **400 Bad Request**: Invalid URL format
- **404 Not Found**: Endpoint not found
- **500 Internal Error**: Model loading/prediction errors
- **Graceful Degradation**: Default responses when model unavailable

### 2. Extension Error Handling
- **Network Errors**: Retry mechanisms for API calls
- **Model Errors**: Fallback to safe classification
- **Storage Errors**: Local fallback for settings
- **User Feedback**: Error notifications and recovery options

---

## 📈 Performance Metrics

### 1. Response Times
- **Feature Extraction**: ~10-50ms
- **Model Prediction**: ~5-20ms
- **API Response**: ~15-70ms total
- **Extension Update**: ~100-200ms

### 2. Accuracy Metrics
- **Model Accuracy**: 85-95% (varies by dataset)
- **False Positives**: <5% for legitimate sites
- **False Negatives**: <10% for phishing sites
- **User Feedback**: Improves accuracy over time

---

## 🔄 Continuous Improvement Cycle

```mermaid
graph TD
    A[User Browsing] --> B[URL Classification]
    B --> C[User Feedback]
    C --> D[Feedback Storage]
    D --> E[Auto-Retrainer]
    E --> F{Retrain Conditions Met?}
    F -->|Yes| G[Model Retraining]
    F -->|No| H[Continue Monitoring]
    G --> I[Improved Model]
    I --> J[Better Classifications]
    J --> A
    H --> A
```

This workflow ensures the Phish Proof system continuously learns and improves from user feedback, providing better protection against phishing attacks over time.


