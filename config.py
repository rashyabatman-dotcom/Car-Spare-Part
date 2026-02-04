"""
============================================================
CONFIGURATION FILE FOR CAR SPARE PARTS E-COMMERCE
============================================================

This file contains all the configuration settings for our Flask application.
Configuration is organized into different classes for different environments
(development, testing, production).

For beginners:
- Configuration keeps sensitive data (like secret keys) in one place
- Different environments need different settings (e.g., debugging on/off)
- Never commit real secret keys to version control!
============================================================
"""

import os
from datetime import timedelta

# Get the base directory of the project
# os.path.abspath gets the absolute path
# os.path.dirname gets the directory name
basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base configuration class.
    
    All other configuration classes inherit from this one.
    Contains settings that are common across all environments.
    """
    
    # Default: don't seed on startup (overridden per environment)
    SEED_ON_STARTUP = False
    
    # SECRET_KEY is used for:
    # - Signing session cookies (to prevent tampering)
    # - CSRF protection in forms
    # - Any cryptographic operations
    # In production, use a long random string stored in environment variable
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # SQLAlchemy settings
    # SQLALCHEMY_DATABASE_URI tells Flask where to find the database
    # We're using SQLite (file-based database) for simplicity
    # Format: sqlite:///path/to/database.db
    _db_uri = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'instance', 'car_spare_parts.db')
    if _db_uri.startswith('postgres://'):
        _db_uri = _db_uri.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_DATABASE_URI = _db_uri
    
    # Disable modification tracking (saves memory)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload settings for product images
    UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)  # Session expires after 7 days
    
    # Pagination settings (how many items per page)
    PARTS_PER_PAGE = 12
    ORDERS_PER_PAGE = 10
    
    # Application settings
    APP_NAME = 'CarParts Pro'
    COMPANY_EMAIL = 'support@carpartspro.com'


class DevelopmentConfig(Config):
    """
    Development configuration.
    
    Used when developing the application locally.
    Features like debugging are enabled for easier development.
    """
    
    DEBUG = True  # Shows detailed error pages
    SQLALCHEMY_ECHO = True  # Prints all SQL queries (helpful for debugging)
    SEED_ON_STARTUP = True  # Auto-seed database when service starts (idempotent)


class ProductionConfig(Config):
    """
    Production configuration.
    
    Used when the application is deployed for real users.
    Security and performance are prioritized.
    """
    
    DEBUG = False
    SQLALCHEMY_ECHO = False
    SEED_ON_STARTUP = False  # Never auto-seed in production
    
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 2,
        'max_overflow': 2,
    }
    
    # In production, these should come from environment variables
    # Never hardcode production secrets!


class TestingConfig(Config):
    """
    Testing configuration.
    
    Used when running automated tests.
    Uses a separate database to avoid affecting real data.
    """
    
    TESTING = True
    SEED_ON_STARTUP = False  # Tests manage their own data
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'  # In-memory database for speed
    WTF_CSRF_ENABLED = False  # Disable CSRF for easier testing


# Dictionary mapping environment names to configuration classes
# This allows us to easily switch configurations
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
