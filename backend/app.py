from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import os
import logging
from datetime import datetime
from config import config
from model.feature_extractor import URLFeatureExtractor
from model.train_model import PhishingModelTrainer
from feedback_storage import FeedbackStorage
from auto_retrain import AutoRetrainer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app(config_name='development'):
    """Flask application factory"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Enable CORS for browser extension
    CORS(app, origins=["chrome-extension://*", "moz-extension://*", "http://localhost:*", "http://127.0.0.1:*"])
    
    # Initialize components
    feature_extractor = URLFeatureExtractor()
    model = None
    feedback_storage = FeedbackStorage()
    auto_retrainer = AutoRetrainer()
    
    def load_model():
        """Load the ML model"""
        nonlocal model
        model_path = app.config['ML_MODEL_PATH']
        
        if os.path.exists(model_path):
            try:
                model = joblib.load(model_path)
                logger.info(f"Model loaded successfully from {model_path}")
                return True
            except Exception as e:
                logger.error(f"Error loading model: {e}")
                return False
        else:
            logger.warning(f"Model file not found at {model_path}")
            return False
    
    def train_and_save_model():
        """Train a new model if none exists"""
        logger.info("Training new model...")
        trainer = PhishingModelTrainer()
        
        # Create sample data and train
        df = trainer.create_sample_data()
        trainer.train_model(df)
        
        # Save model
        trainer.save_model(app.config['ML_MODEL_PATH'])
        
        # Load the trained model
        nonlocal model
        model = trainer.model
        logger.info("New model trained and loaded successfully")
    
    # Load or train model on startup
    if not load_model():
        train_and_save_model()
    
    @app.route('/')
    def home():
        """Health check endpoint"""
        return jsonify({
            'status': 'online',
            'message': 'Phish Proof API is running',
            'version': '1.0.0',
            'timestamp': datetime.now().isoformat()
        })
    
    @app.route('/classify', methods=['POST'])
    def classify_url():
        """Classify a URL as phishing or legitimate"""
        try:
            # Get URL from request
            data = request.get_json()
            
            if not data or 'url' not in data:
                return jsonify({
                    'error': 'URL parameter is required',
                    'example': {'url': 'https://example.com'}
                }), 400
            
            url = data['url'].strip()
            
            if not url:
                return jsonify({'error': 'URL cannot be empty'}), 400
            
            # Validate URL format
            if not (url.startswith('http://') or url.startswith('https://')):
                return jsonify({
                    'error': 'URL must start with http:// or https://',
                    'provided_url': url
                }), 400
            
            if model is None:
                return jsonify({
                    'error': 'ML model not available'
                }), 500
            
            # Check for trusted domains (Google, etc.) before ML processing
            trusted_domains = [
                'google.com', 'google.co.uk', 'google.ca', 'google.com.au',
                'google.de', 'google.fr', 'google.it', 'google.es', 'google.nl',
                'google.se', 'google.no', 'google.dk', 'google.fi', 'google.pl',
                'google.ru', 'google.co.jp', 'google.co.kr', 'google.com.hk',
                'google.com.sg', 'google.com.my', 'google.co.in', 'google.com.br',
                'google.com.mx', 'google.com.ar', 'google.cl', 'google.co.za',
                'google.ae', 'google.co.il', 'google.com.tr', 'google.com.ua',
                'google.com.vn', 'google.co.th', 'google.com.ph', 'google.co.id',
                'google.com.pk', 'google.com.bd', 'google.lk', 'google.com.np',
                'google.com.kh', 'google.com.la', 'google.com.mm', 'google.com.kw',
                'google.com.bh', 'google.com.qa', 'google.com.om', 'google.com.jo',
                'google.com.eg', 'google.com.sa', 'google.com.ly', 'google.com.tn',
                'google.com.dz', 'google.com.ma', 'google.co.ke', 'google.co.ug',
                'google.co.tz', 'google.co.zw', 'google.co.bw', 'google.co.na',
                'google.com.ng', 'google.co.gh', 'google.co.ci', 'google.co.sn',
                'google.co.ml', 'google.co.bf', 'google.co.ne', 'google.co.td',
                'google.co.cm', 'google.co.ao', 'google.co.mz', 'google.co.zm',
                'google.co.mw', 'google.co.ls', 'google.co.sz', 'google.com.et',
                'google.com.sd', 'google.com.ss'
            ]
            
            try:
                from urllib.parse import urlparse
                parsed_url = urlparse(url)
                hostname = parsed_url.hostname.lower()
                
                # Check if it's a Google domain
                if any(hostname == domain or hostname.endswith('.' + domain) for domain in trusted_domains):
                    logger.info(f"Trusted Google domain detected: {hostname}")
                    return jsonify({
                        'url': url,
                        'classification': 'legitimate',
                        'confidence': 1.0,
                        'risk_level': 'low',
                        'reason': 'trusted_google_domain',
                        'timestamp': datetime.now().isoformat()
                    })
                
                # Additional check for Google search patterns
                if 'google' in hostname and ('/search' in parsed_url.path or 'q=' in parsed_url.query):
                    logger.info(f"Google search page detected: {url}")
                    return jsonify({
                        'url': url,
                        'classification': 'legitimate',
                        'confidence': 1.0,
                        'risk_level': 'low',
                        'reason': 'google_search_page',
                        'timestamp': datetime.now().isoformat()
                    })
                    
            except Exception as e:
                logger.warning(f"Error parsing URL for whitelist check: {e}")
            
            # Extract features and make prediction
            features = feature_extractor.extract_features(url)
            features = features.reshape(1, -1)
            
            prediction = model.predict(features)[0]
            probabilities = model.predict_proba(features)[0]
            
            # Prepare response
            classification = 'phishing' if prediction == 1 else 'legitimate'
            confidence = float(probabilities[prediction])
            
            result = {
                'url': url,
                'classification': classification,
                'confidence': confidence,
                'risk_level': get_risk_level(confidence, classification),
                'timestamp': datetime.now().isoformat()
            }
            
            # Log the classification
            logger.info(f"Classified URL: {url} -> {classification} (confidence: {confidence:.2f})")
            
            return jsonify(result)
        
        except Exception as e:
            logger.error(f"Error in classify_url: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    @app.route('/feedback', methods=['POST'])
    def submit_feedback():
        """Submit user feedback about classification accuracy"""
        try:
            data = request.get_json()
            
            required_fields = ['url', 'predicted_classification', 'user_classification']
            if not data or not all(field in data for field in required_fields):
                return jsonify({
                    'error': 'Required fields: url, predicted_classification, user_classification',
                    'example': {
                        'url': 'https://example.com',
                        'predicted_classification': 'legitimate',
                        'user_classification': 'phishing'
                    }
                }), 400
            
            # Prepare feedback data
            feedback_data = {
                'url': data['url'],
                'predicted_classification': data['predicted_classification'],
                'user_classification': data['user_classification'],
                'comment': data.get('comment', ''),
                'user_agent': request.headers.get('User-Agent', 'Unknown')
            }
            
            # Save feedback to storage
            feedback_id = feedback_storage.save_feedback(feedback_data)
            
            # Check if we should retrain the model
            should_retrain, reason = auto_retrainer.should_retrain()
            retrain_message = ""
            
            if should_retrain:
                logger.info("Feedback threshold reached, starting automatic retraining...")
                retrain_success, retrain_message = auto_retrainer.retrain_model()
                if retrain_success:
                    # Reload the model after retraining
                    load_model()
                    retrain_message = "Model automatically retrained and updated!"
                else:
                    retrain_message = f"Retraining failed: {retrain_message}"
            else:
                retrain_message = f"Model will retrain when more feedback is collected ({reason})"
            
            # Log for debugging
            logger.info(f"User feedback saved with ID: {feedback_id}")
            logger.info(f"Retraining status: {retrain_message}")
            
            return jsonify({
                'message': 'Feedback received successfully',
                'feedback_id': feedback_id,
                'retraining_status': retrain_message
            })
        
        except Exception as e:
            logger.error(f"Error in submit_feedback: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    @app.route('/retrain', methods=['POST'])
    def retrain_model():
        """Retrain the model (admin endpoint)"""
        try:
            # In production, add authentication here
            
            logger.info("Retraining model...")
            train_and_save_model()
            
            return jsonify({
                'message': 'Model retrained successfully',
                'timestamp': datetime.now().isoformat()
            })
        
        except Exception as e:
            logger.error(f"Error in retrain_model: {str(e)}")
            return jsonify({
                'error': 'Error retraining model',
                'message': str(e)
            }), 500
    
    @app.route('/stats')
    def get_stats():
        """Get API statistics"""
        # In production, track actual usage statistics
        return jsonify({
            'status': 'operational',
            'model_loaded': model is not None,
            'features_count': len(feature_extractor.get_feature_names()),
            'feature_names': feature_extractor.get_feature_names()
        })
    
    @app.route('/feedback', methods=['GET'])
    def get_feedback():
        """Get all feedback entries"""
        try:
            feedback_list = feedback_storage.get_all_feedback()
            stats = feedback_storage.get_feedback_stats()
            
            return jsonify({
                'feedback': feedback_list,
                'stats': stats,
                'total_count': len(feedback_list)
            })
        except Exception as e:
            logger.error(f"Error getting feedback: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    @app.route('/feedback/<feedback_id>', methods=['GET'])
    def get_feedback_by_id(feedback_id):
        """Get specific feedback by ID"""
        try:
            feedback = feedback_storage.get_feedback_by_id(feedback_id)
            if feedback:
                return jsonify(feedback)
            else:
                return jsonify({
                    'error': 'Feedback not found'
                }), 404
        except Exception as e:
            logger.error(f"Error getting feedback by ID: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    @app.route('/feedback/stats', methods=['GET'])
    def get_feedback_stats():
        """Get feedback statistics"""
        try:
            stats = feedback_storage.get_feedback_stats()
            return jsonify(stats)
        except Exception as e:
            logger.error(f"Error getting feedback stats: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    @app.route('/feedback/<feedback_id>', methods=['DELETE'])
    def delete_feedback(feedback_id):
        """Delete specific feedback by ID"""
        try:
            success = feedback_storage.delete_feedback(feedback_id)
            if success:
                return jsonify({
                    'message': 'Feedback deleted successfully'
                })
            else:
                return jsonify({
                    'error': 'Feedback not found'
                }), 404
        except Exception as e:
            logger.error(f"Error deleting feedback: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    @app.route('/feedback/clear', methods=['DELETE'])
    def clear_all_feedback():
        """Clear all feedback (use with caution)"""
        try:
            success = feedback_storage.clear_all_feedback()
            if success:
                return jsonify({
                    'message': 'All feedback cleared successfully'
                })
            else:
                return jsonify({
                    'error': 'Failed to clear feedback'
                }), 500
        except Exception as e:
            logger.error(f"Error clearing feedback: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    @app.route('/retrain/status', methods=['GET'])
    def get_retrain_status():
        """Get retraining status and statistics"""
        try:
            stats = auto_retrainer.get_retraining_stats()
            should_retrain, reason = auto_retrainer.should_retrain()
            
            return jsonify({
                'retraining_stats': stats,
                'should_retrain': should_retrain,
                'retrain_reason': reason,
                'model_last_updated': datetime.now().isoformat()
            })
        except Exception as e:
            logger.error(f"Error getting retrain status: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    @app.route('/retrain/manual', methods=['POST'])
    def manual_retrain():
        """Manually trigger model retraining"""
        try:
            success, message = auto_retrainer.retrain_model()
            if success:
                # Reload the model after retraining
                load_model()
                return jsonify({
                    'message': 'Model retrained successfully',
                    'details': message
                })
            else:
                return jsonify({
                    'error': 'Retraining failed',
                    'details': message
                }), 400
        except Exception as e:
            logger.error(f"Error in manual retrain: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e)
            }), 500
    
    @app.route('/feedback_dashboard.html')
    def feedback_dashboard():
        """Serve the feedback dashboard HTML page"""
        try:
            with open('feedback_dashboard.html', 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return jsonify({
                'error': 'Feedback dashboard not found'
            }), 404
    
    @app.route('/enhanced_dashboard.html')
    def enhanced_dashboard():
        """Serve the enhanced feedback dashboard HTML page"""
        try:
            with open('enhanced_dashboard.html', 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return jsonify({
                'error': 'Enhanced dashboard not found'
            }), 404
    
    def get_risk_level(confidence, classification):
        """Determine risk level based on confidence and classification"""
        if classification == 'legitimate':
            return 'low'
        else:  # phishing
            if confidence >= 0.8:
                return 'high'
            elif confidence >= 0.6:
                return 'medium'
            else:
                return 'low'
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

def main():
    """Run the Flask application"""
    app = create_app()
    
    host = app.config['API_HOST']
    port = int(os.environ.get('PORT', app.config['API_PORT']))
    debug = app.config['DEBUG']
    
    print(f"🛡️  Phish Proof API starting on http://{host}:{port}")
    print(f"📊 Debug mode: {debug}")
    print(f"🔍 Available endpoints:")
    print(f"   GET  / - Health check")
    print(f"   POST /classify - Classify URL")
    print(f"   POST /feedback - Submit feedback")
    print(f"   GET  /stats - API statistics")
    
    app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    main() 