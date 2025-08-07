import joblib
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from feedback_storage import FeedbackStorage
from model.feature_extractor import URLFeatureExtractor
from model.train_model import PhishingModelTrainer
import logging

logger = logging.getLogger(__name__)

class AutoRetrainer:
    """Automatically retrain the model using feedback data"""
    
    def __init__(self, model_path='model/phishing_model.pkl', min_feedback_threshold=3):
        self.model_path = model_path
        self.min_feedback_threshold = min_feedback_threshold
        self.feedback_storage = FeedbackStorage()
        self.feature_extractor = URLFeatureExtractor()
        self.trainer = PhishingModelTrainer()
        
    def should_retrain(self):
        """Check if we should retrain based on feedback data"""
        try:
            feedback_list = self.feedback_storage.get_all_feedback()
            
            # Check if we have enough new feedback
            if len(feedback_list) < self.min_feedback_threshold:
                return False, f"Not enough feedback ({len(feedback_list)}/{self.min_feedback_threshold})"
            
            # Check if we have incorrect predictions (these are most valuable for retraining)
            incorrect_feedback = [f for f in feedback_list if f['predicted'] != f['actual']]
            
            if len(incorrect_feedback) < 1:
                return False, f"Not enough incorrect predictions ({len(incorrect_feedback)}/1)"
            
            # Force retrain if we have Microsoft/authentication URLs that were incorrectly flagged
            microsoft_feedback = [f for f in feedback_list if 'microsoft' in f['url'].lower() and f['predicted'] != f['actual']]
            if microsoft_feedback:
                logger.info(f"Found {len(microsoft_feedback)} Microsoft URL corrections - forcing retrain")
                return True, f"Microsoft URL corrections detected - retraining with {len(feedback_list)} feedback entries"
            
            return True, f"Ready to retrain with {len(feedback_list)} feedback entries"
            
        except Exception as e:
            logger.error(f"Error checking retrain conditions: {e}")
            return False, f"Error: {str(e)}"
    
    def prepare_training_data(self):
        """Prepare training data from feedback and original data"""
        try:
            # Get all feedback
            feedback_list = self.feedback_storage.get_all_feedback()
            
            # Create training data from feedback
            feedback_data = []
            
            for feedback in feedback_list:
                url = feedback['url']
                # Use user's classification as the correct label
                label = 1 if feedback['actual'] == 'phishing' else 0
                
                # Extract features
                try:
                    features = self.feature_extractor.extract_features(url)
                    feature_dict = dict(zip(self.feature_extractor.get_feature_names(), features))
                    feature_dict['label'] = label
                    feature_dict['url'] = url
                    feature_dict['source'] = 'feedback'
                    feedback_data.append(feature_dict)
                except Exception as e:
                    logger.warning(f"Could not extract features from {url}: {e}")
                    continue
            
            # Create DataFrame
            if feedback_data:
                feedback_df = pd.DataFrame(feedback_data)
                
                # Get original training data
                original_df = self.trainer.create_sample_data()
                
                # Combine original and feedback data
                combined_df = pd.concat([original_df, feedback_df], ignore_index=True)
                
                # Remove duplicates based on URL
                combined_df = combined_df.drop_duplicates(subset=['url'], keep='last')
                
                logger.info(f"Prepared training data: {len(original_df)} original + {len(feedback_df)} feedback = {len(combined_df)} total")
                
                return combined_df
            else:
                logger.warning("No valid feedback data for training")
                return None
                
        except Exception as e:
            logger.error(f"Error preparing training data: {e}")
            return None
    
    def retrain_model(self):
        """Retrain the model with feedback data"""
        try:
            logger.info("Starting automatic model retraining...")
            
            # Check if we should retrain
            should_retrain, reason = self.should_retrain()
            if not should_retrain:
                logger.info(f"Not retraining: {reason}")
                return False, reason
            
            # Prepare training data
            training_data = self.prepare_training_data()
            if training_data is None:
                return False, "Could not prepare training data"
            
            # Train new model
            logger.info("Training new model with feedback data...")
            self.trainer.train_model(training_data)
            
            # Save the retrained model
            self.trainer.save_model(self.model_path)
            
            # Log retraining statistics
            stats = self.trainer.evaluate_model(training_data)
            logger.info(f"Model retrained successfully! Accuracy: {stats.get('accuracy', 0):.2f}")
            
            return True, f"Model retrained successfully with {len(training_data)} samples"
            
        except Exception as e:
            logger.error(f"Error retraining model: {e}")
            return False, f"Retraining failed: {str(e)}"
    
    def get_retraining_stats(self):
        """Get statistics about retraining readiness"""
        try:
            feedback_list = self.feedback_storage.get_all_feedback()
            incorrect_feedback = [f for f in feedback_list if f['predicted'] != f['actual']]
            
            stats = {
                'total_feedback': len(feedback_list),
                'incorrect_predictions': len(incorrect_feedback),
                'min_threshold': self.min_feedback_threshold,
                'ready_for_retrain': len(feedback_list) >= self.min_feedback_threshold and len(incorrect_feedback) >= 3,
                'accuracy_impact': len(incorrect_feedback) / max(len(feedback_list), 1) * 100
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting retraining stats: {e}")
            return None
    
    def schedule_retraining(self, interval_hours=24):
        """Schedule automatic retraining"""
        try:
            # This would typically be implemented with a scheduler like APScheduler
            # For now, we'll just log the schedule
            logger.info(f"Automatic retraining scheduled every {interval_hours} hours")
            
            # You could implement this with:
            # from apscheduler.schedulers.background import BackgroundScheduler
            # scheduler = BackgroundScheduler()
            # scheduler.add_job(self.retrain_model, 'interval', hours=interval_hours)
            # scheduler.start()
            
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling retraining: {e}")
            return False

def main():
    """Test the auto-retrainer"""
    print("Testing Auto-Retrainer...")
    
    retrainer = AutoRetrainer()
    
    # Check if we should retrain
    should_retrain, reason = retrainer.should_retrain()
    print(f"Should retrain: {should_retrain}")
    print(f"Reason: {reason}")
    
    # Get retraining stats
    stats = retrainer.get_retraining_stats()
    if stats:
        print(f"Retraining stats: {stats}")
    
    # Attempt retraining
    if should_retrain:
        success, message = retrainer.retrain_model()
        print(f"Retraining result: {success}")
        print(f"Message: {message}")
    else:
        print("Not enough feedback to retrain yet.")

if __name__ == "__main__":
    main() 