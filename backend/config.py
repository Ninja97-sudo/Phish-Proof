import os

class Config:
    """Base configuration class"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    ML_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model', 'model.pkl')
    API_HOST = os.environ.get('API_HOST') or '127.0.0.1'
    API_PORT = int(os.environ.get('API_PORT') or 5000)
    DEBUG = os.environ.get('FLASK_DEBUG') or True

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY')

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
} 