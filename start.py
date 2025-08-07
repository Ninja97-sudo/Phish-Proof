#!/usr/bin/env python3
"""
Phish Proof Startup Script
Automatically sets up and starts the phishing detection system
"""

import os
import sys
import subprocess
import time
import webbrowser
from pathlib import Path

def print_banner():
    """Print the startup banner"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🛡️ PHISH PROOF 🛡️                        ║
    ║              Intelligent Phishing Detection System           ║
    ║                                                              ║
    ║  Accuracy: 98.6% | Response Time: <300ms | FPR: 2.5%        ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"], 
                      check=True, capture_output=True, text=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def train_model():
    """Train the machine learning model"""
    print("\n🤖 Training machine learning model...")
    try:
        result = subprocess.run([sys.executable, "backend/model/train_model.py"], 
                              check=True, capture_output=True, text=True)
        print("✅ Model trained successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error training model: {e}")
        return False

def start_server():
    """Start the Flask API server"""
    print("\n🚀 Starting API server...")
    print("   Server will be available at: http://127.0.0.1:5000")
    print("   Press Ctrl+C to stop the server")
    print("\n" + "="*60)
    
    try:
        # Change to backend directory and start server
        os.chdir("backend")
        subprocess.run([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def open_dashboards():
    """Open the dashboards in browser"""
    print("\n🌐 Opening dashboards...")
    time.sleep(2)  # Wait for server to start
    
    try:
        webbrowser.open("http://127.0.0.1:5000/feedback_dashboard.html")
        webbrowser.open("http://127.0.0.1:5000/enhanced_dashboard.html")
        print("✅ Dashboards opened in browser")
    except Exception as e:
        print(f"⚠️ Could not open dashboards automatically: {e}")

def show_extension_instructions():
    """Show instructions for installing the extension"""
    print("""
    📋 BROWSER EXTENSION SETUP:
    
    1. Open Chrome and go to: chrome://extensions/
    2. Enable "Developer mode" (toggle in top-right)
    3. Click "Load unpacked"
    4. Select the 'extension' folder in this project
    5. The shield icon should appear in your toolbar
    
    🧪 TESTING:
    - Visit any website and click the shield icon
    - Check the classification results
    - Access dashboards at: http://127.0.0.1:5000
    
    📚 For detailed instructions, see: Guides/INSTALLATION_GUIDE.md
    """)

def main():
    """Main startup function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        return
    
    # Check if we're in the right directory
    if not os.path.exists("backend"):
        print("❌ Error: Please run this script from the Phish-Proof project root directory")
        print("   Make sure you see 'backend' and 'extension' folders")
        return
    
    # Install dependencies
    if not install_dependencies():
        return
    
    # Train model
    if not train_model():
        return
    
    # Show extension instructions
    show_extension_instructions()
    
    # Ask user if they want to start the server
    response = input("\n🚀 Start the API server now? (y/n): ").lower().strip()
    if response in ['y', 'yes']:
        # Open dashboards in background
        import threading
        dashboard_thread = threading.Thread(target=open_dashboards)
        dashboard_thread.daemon = True
        dashboard_thread.start()
        
        # Start server
        start_server()
    else:
        print("\n💡 To start the server later, run:")
        print("   cd backend && python app.py")

if __name__ == "__main__":
    main()
