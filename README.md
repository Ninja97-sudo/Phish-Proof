# 🛡️ Phish Proof - Intelligent Phishing Detection

A real-time browser extension that uses machine learning to detect and warn users about phishing websites with **98.6% accuracy**.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3.3-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## ✨ Features

- **Real-time phishing detection** using machine learning
- **Browser extension** for Chrome/Chromium
- **Flask API backend** with RESTful endpoints
- **98.6% accuracy** on phishing detection
- **<300ms response time** for URL classification
- **2.5% false positive rate** - minimal false alarms
- **Interactive dashboards** for monitoring and analytics
- **Auto-retraining** capabilities with user feedback

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Chrome/Chromium browser
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/Phish-Proof.git
   cd Phish-Proof
   ```

2. **Set up the backend**
   ```bash
   cd backend
   pip install -r requirements.txt
   python model/train_model.py
   python app.py
   ```

3. **Install the browser extension**
   - Open Chrome and go to `chrome://extensions/`
   - Enable "Developer mode"
   - Click "Load unpacked" and select the `extension` folder

4. **Test the system**
   - Visit any website and click the shield icon
   - Check the classification results

## 📊 Performance Metrics

| Metric | Value |
|--------|-------|
| **Model Accuracy** | 98.6% |
| **Response Time** | <300ms |
| **False Positive Rate** | 2.5% |
| **User Satisfaction** | 4.6/5 |

## 🏗️ Architecture

```
Phish-Proof/
├── backend/                 # Flask API & ML model
│   ├── app.py              # Main API server
│   ├── model/              # Machine learning components
│   ├── data/               # Training datasets
│   └── requirements.txt    # Python dependencies
├── extension/              # Browser extension
│   ├── manifest.json       # Extension configuration
│   ├── popup/             # Extension UI
│   └── icons/             # Extension icons
└── Guides/                # Documentation
```

## 🔧 API Endpoints

- `POST /classify` - Classify a URL as phishing or legitimate
- `POST /feedback` - Submit user feedback
- `GET /stats` - Get classification statistics
- `GET /feedback_dashboard.html` - Interactive feedback dashboard

## 🧪 Testing

Test the API directly:
```bash
curl -X POST http://127.0.0.1:5000/classify \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.google.com"}'
```

## 📈 Model Performance

### Confusion Matrix
|                    | Predicted Phishing | Predicted Legitimate |
|--------------------|-------------------|---------------------|
| **Actual Phishing** | 99 (TP)           | 1 (FN)              |
| **Actual Legitimate** | 1 (FP)           | 39 (TN)             |

### Key Features
- **Slash count** (34.2%) - URLs with many slashes
- **Digit count** (18.9%) - URLs with numbers  
- **Special character count** (11.8%) - URLs with special characters
- **Subdomain count** (7.5%) - URLs with multiple subdomains

## 🎯 Use Cases

- **Personal browsing protection** - Detect phishing sites in real-time
- **Enterprise security** - Protect employees from phishing attacks
- **Educational tool** - Learn about phishing detection techniques
- **Research platform** - Study machine learning in cybersecurity

## 🔍 Dashboard Access

- **Feedback Dashboard**: `http://127.0.0.1:5000/feedback_dashboard.html`
- **Enhanced Dashboard**: `http://127.0.0.1:5000/enhanced_dashboard.html`

## 🛠️ Development

### Adding Custom URLs
Edit `backend/data/test_dataset.csv` to add your own URLs for training.

### Modifying Model Parameters
Adjust the Random Forest classifier in `backend/model/train_model.py`.

### Customizing Extension
Modify files in the `extension/` folder to change the UI and behavior.

## 📚 Documentation

- [Installation Guide](Guides/INSTALLATION_GUIDE.md) - Detailed setup instructions
- [Troubleshooting Guide](Guides/TROUBLESHOOTING.md) - Common issues and solutions
- [API Documentation](Guides/API_GUIDE.md) - Complete API reference

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with Flask and scikit-learn
- Uses tldextract for domain analysis
- Chrome Extension Manifest V3

## 📞 Support

If you encounter issues:
1. Check the [Troubleshooting Guide](Guides/TROUBLESHOOTING.md)
2. Review the [Installation Guide](Guides/INSTALLATION_GUIDE.md)
3. Open an issue on GitHub

---

**⭐ Star this repository if you find it helpful!**

**🛡️ Stay safe online with Phish Proof!** 