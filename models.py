"""
Database models for MediPredict application
Defines all data structures and relationships
"""

from database import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    """
    User model for storing user account information
    Each user can have multiple screening results
    """
    __tablename__ = 'users'
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # User credentials
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # User profile information
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    location = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    
    # Account metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    symptom_results = db.relationship('SymptomResult', backref='user', lazy=True, cascade='all, delete-orphan')
    biomarker_results = db.relationship('BiomarkerResult', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """
        Hash and store user password securely
        
        Args:
            password (str): Plain text password
        """
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """
        Verify user password against stored hash
        
        Args:
            password (str): Plain text password to check
            
        Returns:
            bool: True if password matches, False otherwise
        """
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """
        Convert user object to dictionary for JSON responses
        Excludes sensitive information like password hash
        
        Returns:
            dict: User data as dictionary
        """
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'age': self.age,
            'location': self.location,
            'phone': self.phone,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self):
        return f'<User {self.email}>'


class SymptomResult(db.Model):
    """
    Model for storing symptom checker results
    Linked to User model via foreign key
    """
    __tablename__ = 'symptom_results'
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign key to User
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Input data
    symptoms = db.Column(db.JSON, nullable=False)  # List of symptoms
    
    # Results
    predictions = db.Column(db.JSON, nullable=False)  # List of predictions with probabilities
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """
        Convert symptom result object to dictionary
        
        Returns:
            dict: Symptom result data
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'symptoms': self.symptoms,
            'predictions': self.predictions,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<SymptomResult {self.id}>'


class BiomarkerResult(db.Model):
    """
    Model for storing biomarker analysis results
    Linked to User model via foreign key
    """
    __tablename__ = 'biomarker_results'
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign key to User
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Input data
    health_issue = db.Column(db.String(50), nullable=False)  # diabetes, thyroid, cardiovascular
    biomarkers = db.Column(db.JSON, nullable=False)  # Dictionary of biomarker values
    
    # Results
    health_status = db.Column(db.String(20))  # good, warning, critical
    summary = db.Column(db.Text)  # Summary of analysis
    details = db.Column(db.JSON)  # Detailed analysis for each biomarker
    recommendations = db.Column(db.JSON)  # List of recommendations
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """
        Convert biomarker result object to dictionary
        
        Returns:
            dict: Biomarker result data
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'health_issue': self.health_issue,
            'biomarkers': self.biomarkers,
            'health_status': self.health_status,
            'summary': self.summary,
            'details': self.details,
            'recommendations': self.recommendations,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<BiomarkerResult {self.id} - {self.health_issue}>'
