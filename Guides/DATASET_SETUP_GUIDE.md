# 📊 Dataset Setup Guide for Phish Proof

## 📍 Current Data Location

The training data is currently located in:
- **File**: `backend/model/train_model.py`
- **Method**: `create_sample_data()`
- **Current Size**: 42 URLs (27 legitimate + 15 synthetic phishing)

## 🔧 New Data Loader System

I've created a new data loader system that allows you to import from various sources:

### **Files Created:**
1. `backend/model/data_loader.py` - Main data loader class
2. `backend/test_data_loader.py` - Test script
3. Updated `backend/model/train_model.py` - Now uses the data loader

## 📚 How to Import External Datasets

### **Method 1: Load from CSV File**

```python
from model.train_model import PhishingModelTrainer

trainer = PhishingModelTrainer()

# Load from CSV file
df = trainer.load_from_csv('path/to/your/dataset.csv')

# Train the model
accuracy = trainer.train_model(df)
```

**CSV Format Required:**
```csv
url,label
https://www.google.com,0
https://www.microsoft.com,0
http://fake-paypal-verification.badsite.com,1
https://amazon-security-alert.suspicious.tk,1
```

### **Method 2: Load from Remote URL**

```python
# Load from a remote CSV file
df = trainer.load_from_url('https://example.com/dataset.csv')
```

### **Method 3: Use Custom Data Loader**

```python
from model.data_loader import DatasetLoader

loader = DatasetLoader()

# Load with custom column names
df = loader.load_from_csv('your_file.csv', 'url_column', 'label_column')

# Save processed dataset
loader.save_dataset(df, 'processed_dataset.csv')
```

## 🎯 Popular Phishing Datasets

### **1. PhishTank Dataset**
- **URL**: https://www.phishtank.com/
- **Format**: CSV with phishing URLs
- **Access**: Free API available
- **Size**: Millions of verified phishing URLs

### **2. OpenPhish Dataset**
- **URL**: https://openphish.com/
- **Format**: Various formats available
- **Access**: Free and commercial options
- **Features**: Real-time phishing feeds

### **3. University of New Brunswick Phishing Corpus**
- **URL**: https://www.unb.ca/cic/datasets/url-2016.html
- **Format**: CSV/JSON
- **Access**: Free for research
- **Size**: ~2.3 million URLs

### **4. Kaggle Phishing Dataset**
- **URL**: https://www.kaggle.com/datasets/shashwatwork/phishing-url-dataset
- **Format**: CSV
- **Access**: Free
- **Size**: ~10,000 URLs with features

### **5. CICIDS2017 Dataset**
- **URL**: https://www.unb.ca/cic/datasets/ids-2017.html
- **Format**: Various formats
- **Access**: Free for research
- **Features**: Includes network traffic data

## 🛠️ Step-by-Step Setup

### **Step 1: Download a Dataset**

```bash
# Example: Download from Kaggle
kaggle datasets download -d shashwatwork/phishing-url-dataset
unzip phishing-url-dataset.zip
```

### **Step 2: Prepare Your CSV File**

Your CSV should have this structure:
```csv
url,label
https://www.google.com,0
https://www.microsoft.com,0
http://fake-paypal-verification.badsite.com,1
https://amazon-security-alert.suspicious.tk,1
```

**Column Requirements:**
- `url`: The website URL
- `label`: 0 for legitimate, 1 for phishing

### **Step 3: Load and Train**

```python
from model.train_model import PhishingModelTrainer

# Initialize trainer
trainer = PhishingModelTrainer()

# Load your dataset
df = trainer.load_from_csv('your_dataset.csv')

# Train the model
accuracy = trainer.train_model(df)

print(f"Model accuracy: {accuracy:.2f}")
```

### **Step 4: Save the Trained Model**

```python
# Save the trained model
trainer.save_model('backend/model/phishing_model.pkl')
```

## 🔄 Retrain with New Data

### **Automatic Retraining**
The system automatically retrains when:
- You have at least 3 feedback entries
- You have at least 1 incorrect prediction

### **Manual Retraining**
```bash
# Trigger manual retraining
curl -X POST http://127.0.0.1:5000/retrain/manual
```

## 📊 Dataset Enhancement Tips

### **1. Balance Your Dataset**
- Aim for roughly equal numbers of legitimate and phishing URLs
- Too many phishing URLs can cause false positives
- Too many legitimate URLs can miss real threats

### **2. Include Diverse URL Types**
- **Legitimate**: Major websites, authentication pages, e-commerce, social media
- **Phishing**: Suspicious domains, urgent language, fake authentication pages

### **3. Feature-Rich URLs**
Include URLs with various characteristics:
- Different TLDs (.com, .org, .tk, .ml, etc.)
- Various URL lengths
- Different special characters
- Subdomains and paths

### **4. Real-World Examples**
- Use actual phishing URLs from recent campaigns
- Include legitimate URLs from popular services
- Add authentication and login pages

## 🧪 Testing Your Dataset

Run the test script to verify your setup:

```bash
cd backend
python test_data_loader.py
```

This will:
- Test the data loader functionality
- Train a model with your data
- Show accuracy metrics
- Create sample files

## 🚀 Next Steps

1. **Download a real phishing dataset** (PhishTank, Kaggle, etc.)
2. **Prepare your CSV file** with the correct format
3. **Load and train** using the new data loader
4. **Test the model** with real URLs
5. **Use the feedback system** to continuously improve

## 📝 Example Implementation

Here's a complete example:

```python
from model.train_model import PhishingModelTrainer
from model.data_loader import DatasetLoader

# Load your dataset
loader = DatasetLoader()
df = loader.load_from_csv('your_phishing_dataset.csv')

# Train the model
trainer = PhishingModelTrainer()
accuracy = trainer.train_model(df)

# Save the model
trainer.save_model('backend/model/phishing_model.pkl')

print(f"Model trained with {len(df)} URLs, accuracy: {accuracy:.2f}")
```

This setup will significantly improve your model's accuracy and reduce false positives! 