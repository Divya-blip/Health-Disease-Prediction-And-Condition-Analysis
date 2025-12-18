"""
Database initialization and setup for MediPredict
Handles database connection and table creation
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Initialize SQLAlchemy instance
# This will be configured in app.py with the Flask app
db = SQLAlchemy()

def init_db(app):
    """
    Initialize the database with the Flask app
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    
    with app.app_context():
        # Create all database tables
        db.create_all()
        print("✓ Database initialized successfully")

def create_tables():
    """
    Create all database tables
    Should be called within Flask application context
    """
    db.create_all()
    print("✓ All database tables created")

def drop_tables():
    """
    Drop all database tables
    WARNING: This will delete all data!
    Should only be used in development or testing
    """
    db.drop_all()
    print("⚠ All database tables dropped")

def reset_database():
    """
    Reset the database by dropping and recreating all tables
    WARNING: This will delete all data!
    """
    drop_tables()
    create_tables()
    print("✓ Database reset complete")
