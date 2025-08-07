import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import joblib
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from feature_extractor import URLFeatureExtractor
from data_loader import DatasetLoader

class PhishingModelTrainer:
    """Train a Random Forest model for phishing URL detection"""
    
    def __init__(self):
        self.feature_extractor = URLFeatureExtractor()
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
    def create_sample_data(self):
        """Load actual training data from CSV file"""
        # Load the full dataset of 697 URLs
        loader = DatasetLoader()
        df = loader.load_from_csv('data/test_dataset.csv')
        print(f"Loaded dataset: {len(df)} URLs")
        print(f"Phishing URLs: {len(df[df['label']==1])}")
        print(f"Legitimate URLs: {len(df[df['label']==0])}")
        return df
    
    def load_from_csv(self, filepath):
        """Load training data from CSV file"""
        loader = DatasetLoader()
        return loader.load_from_csv(filepath)
    
    def load_from_url(self, url):
        """Load training data from remote URL"""
        loader = DatasetLoader()
        return loader.load_from_url(url)
    
    def prepare_features(self, df):
        """Extract features from URLs"""
        print("Extracting features from URLs...")
        
        features_list = []
        for url in df['url']:
            features = self.feature_extractor.extract_features(url)
            features_list.append(features)
        
        feature_matrix = np.array(features_list)
        feature_names = self.feature_extractor.get_feature_names()
        
        return feature_matrix, feature_names
    
    def train_model(self, df):
        """Train the Random Forest model"""
        print("Training phishing detection model...")
        
        # Extract features
        X, feature_names = self.prepare_features(df)
        y = df['label'].values
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Train model
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Model Accuracy: {accuracy:.2f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, 
                                  target_names=['Legitimate', 'Phishing']))
        
        # Cross-validation score
        cv_scores = cross_val_score(self.model, X, y, cv=5)
        print(f"\nCross-validation Accuracy: {cv_scores.mean():.2f} (+/- {cv_scores.std() * 2:.2f})")
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nTop 10 Important Features:")
        print(feature_importance.head(10))
        
        return accuracy
    
    def save_model(self, filepath='model.pkl'):
        """Save the trained model"""
        model_dir = os.path.dirname(filepath)
        if model_dir and not os.path.exists(model_dir):
            os.makedirs(model_dir)
            
        joblib.dump(self.model, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath='model.pkl'):
        """Load a trained model"""
        if os.path.exists(filepath):
            self.model = joblib.load(filepath)
            print(f"Model loaded from {filepath}")
            return True
        else:
            print(f"Model file {filepath} not found")
            return False
    
    def predict(self, url):
        """Predict if a URL is phishing or legitimate"""
        features = self.feature_extractor.extract_features(url)
        features = features.reshape(1, -1)
        
        prediction = self.model.predict(features)[0]
        probability = self.model.predict_proba(features)[0]
        
        return {
            'prediction': int(prediction),
            'classification': 'phishing' if prediction == 1 else 'legitimate',
            'confidence': float(probability[prediction])
        }
    
    def evaluate_model(self, df):
        """Evaluate the model on given data"""
        try:
            X, feature_names = self.prepare_features(df)
            y = df['label'].values
            
            y_pred = self.model.predict(X)
            accuracy = accuracy_score(y, y_pred)
            
            return {
                'accuracy': accuracy,
                'predictions': len(y_pred),
                'correct_predictions': sum(y == y_pred)
            }
        except Exception as e:
            return {
                'accuracy': 0.0,
                'predictions': 0,
                'correct_predictions': 0,
                'error': str(e)
            }

def main():
    """Main training function"""
    trainer = PhishingModelTrainer()
    
    # Create sample data (replace with real dataset)
    print("Creating sample training data...")
    df = trainer.create_sample_data()
    print(f"Dataset size: {len(df)} URLs")
    
    # Train model
    accuracy = trainer.train_model(df)
    
    # Save model
    model_path = os.path.join(os.path.dirname(__file__), 'model.pkl')
    trainer.save_model(model_path)
    
    # Test prediction
    test_url = "https://secure-banking-update.suspicious.tk"
    result = trainer.predict(test_url)
    print(f"\nTest prediction for '{test_url}':")
    print(f"Classification: {result['classification']}")
    print(f"Confidence: {result['confidence']:.2f}")

if __name__ == "__main__":
    main() 