"""
Configuration file for MediPredict Flask application
Contains all application settings and constants
"""

import os
from datetime import timedelta

# Base directory of the application
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    """
    Main configuration class for Flask application
    Contains all settings needed for the app to run
    """
    
    # Base directory - accessible from Flask config
    BASE_DIR = BASE_DIR
    
    # Flask secret key for session management and security
    # In production, this should be a random string from environment variables
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database configuration
    # Using SQLite for simplicity - can be changed to PostgreSQL/MySQL for production
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'data', 'medipredict.db')
    
    # Disable SQLAlchemy modification tracking (saves resources)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JSON configuration
    # Ensure JSON responses are properly formatted
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    
    # Session configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = True  # Only send cookies over HTTPS in production
    SESSION_COOKIE_HTTPONLY = True  # Prevent JavaScript access to session cookies
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
    
    # API configuration
    API_VERSION = 'v1'
    API_PREFIX = f'/api/{API_VERSION}'
    
    # Application settings
    DEBUG = os.environ.get('FLASK_DEBUG', 'True') == 'True'
    TESTING = False
    
    # File upload settings (if needed for future features)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    
    # ML Model settings
    MIN_SYMPTOMS_REQUIRED = 3  # Minimum symptoms needed for analysis
    MIN_BIOMARKERS_REQUIRED = 1  # Minimum biomarkers needed for analysis
    
    # Security settings
    BCRYPT_LOG_ROUNDS = 12  # For password hashing
    
    # CORS settings (if you need cross-origin requests)
    CORS_HEADERS = 'Content-Type'

class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    TESTING = False
    # In production, ensure all sensitive configs come from environment variables

class TestingConfig(Config):
    """Testing environment configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'  # Use in-memory database for tests

# Config dictionary for easy access
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
