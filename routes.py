"""
Routes file for MediPredict Flask application
Contains all API endpoints and page routes
"""

from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from database import db
from models import User, SymptomResult, BiomarkerResult
from ml_engine import SymptomAnalyzer, BiomarkerAnalyzer
from datetime import datetime
import secrets

# Create Blueprint for routes
main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

# Initialize analyzers
symptom_analyzer = SymptomAnalyzer()
biomarker_analyzer = BiomarkerAnalyzer()

# ===============================================
# PAGE ROUTES (HTML Templates)
# ===============================================

@main_bp.route('/')
def index():
    """
    Render the home page
    """
    return render_template('index.html')

@main_bp.route('/login')
def login_page():
    """
    Render the login page
    """
    return render_template('login.html')

@main_bp.route('/signup')
def signup_page():
    """
    Render the signup page
    """
    return render_template('signup.html')

@main_bp.route('/profile')
def profile_page():
    """
    Render the user profile page
    Requires user to be logged in
    """
    return render_template('profile.html')

@main_bp.route('/symptom-checker')
def symptom_checker_page():
    """
    Render the symptom checker page
    """
    return render_template('symptom_checker.html')

@main_bp.route('/biomarker-form')
def biomarker_form_page():
    """
    Render the biomarker form page
    """
    return render_template('biomarker_form.html')

@main_bp.route('/result')
def result_page():
    """
    Render the symptom checker result page
    """
    return render_template('result.html')

@main_bp.route('/biomarker-result')
def biomarker_result_page():
    """
    Render the biomarker analysis result page
    """
    return render_template('biomarker_result.html')

# ===============================================
# AUTHENTICATION API ENDPOINTS
# ===============================================

@api_bp.route('/auth/signup', methods=['POST'])
def signup():
    """
    User signup endpoint
    Creates a new user account
    
    Request body:
        - name: User's full name
        - email: User's email address
        - password: User's password
        - age: User's age (optional)
        - location: User's location (optional)
    
    Returns:
        JSON response with success status
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or not all(k in data for k in ['name', 'email', 'password']):
            return jsonify({
                'success': False,
                'message': 'Missing required fields: name, email, password'
            }), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({
                'success': False,
                'message': 'Email already registered'
            }), 400
        
        # Create new user
        new_user = User(
            name=data['name'],
            email=data['email'],
            age=data.get('age'),
            location=data.get('location'),
            phone=data.get('phone')
        )
        new_user.set_password(data['password'])
        
        # Save to database
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Account created successfully',
            'user': new_user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Signup failed: {str(e)}'
        }), 500

@api_bp.route('/auth/login', methods=['POST'])
def login():
    """
    User login endpoint
    Authenticates user and creates session
    
    Request body:
        - email: User's email
        - password: User's password
    
    Returns:
        JSON response with user data and token
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or not all(k in data for k in ['email', 'password']):
            return jsonify({
                'success': False,
                'message': 'Missing email or password'
            }), 400
        
        # Find user
        user = User.query.filter_by(email=data['email']).first()
        
        # Verify credentials
        if not user or not user.check_password(data['password']):
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        # Update last login time
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Create session
        session['user_id'] = user.id
        session['email'] = user.email
        
        # Generate a simple token (in production, use JWT)
        token = secrets.token_urlsafe(32)
        session['token'] = token
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user': user.to_dict(),
            'token': token
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Login failed: {str(e)}'
        }), 500

@api_bp.route('/auth/logout', methods=['POST'])
def logout():
    """
    User logout endpoint
    Clears user session
    
    Returns:
        JSON response confirming logout
    """
    session.clear()
    return jsonify({
        'success': True,
        'message': 'Logged out successfully'
    }), 200

# ===============================================
# PROFILE API ENDPOINTS
# ===============================================

@api_bp.route('/profile/update', methods=['PUT'])
def update_profile():
    """
    Update user profile endpoint
    
    Request body:
        - name: User's name (optional)
        - age: User's age (optional)
        - location: User's location (optional)
        - phone: User's phone (optional)
    
    Returns:
        JSON response with updated user data
    """
    try:
        # Check if user is logged in
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'message': 'Not authenticated'
            }), 401
        
        data = request.get_json()
        user = User.query.get(session['user_id'])
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Update fields if provided
        if 'name' in data:
            user.name = data['name']
        if 'age' in data:
            user.age = data['age']
        if 'location' in data:
            user.location = data['location']
        if 'phone' in data:
            user.phone = data['phone']
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Update failed: {str(e)}'
        }), 500

# ===============================================
# SYMPTOM CHECKER API ENDPOINTS
# ===============================================

@api_bp.route('/symptoms', methods=['POST'])
def analyze_symptoms():
    """
    Symptom analysis endpoint
    Analyzes user symptoms and returns predictions
    
    Request body:
        - symptoms: List of symptom identifiers
        - user_id: User ID (optional, for saving results)
    
    Returns:
        JSON response with predictions
    """
    try:
        data = request.get_json()
        
        # Validate input
        if not data or 'symptoms' not in data:
            return jsonify({
                'success': False,
                'message': 'Missing symptoms data'
            }), 400
        
        symptoms = data['symptoms']
        
        # Validate minimum symptoms
        if len(symptoms) < 3:
            return jsonify({
                'success': False,
                'message': 'Please select at least 3 symptoms'
            }), 400
        
        # Perform analysis
        analysis_result = symptom_analyzer.analyze(symptoms)
        
        if not analysis_result['success']:
            return jsonify(analysis_result), 400
        
        # Save result to database if user is logged in
        user_id = data.get('user_id') or session.get('user_id')
        if user_id:
            symptom_result = SymptomResult(
                user_id=user_id,
                symptoms=symptoms,
                predictions=analysis_result['predictions']
            )
            db.session.add(symptom_result)
            db.session.commit()
        
        return jsonify(analysis_result), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Analysis failed: {str(e)}'
        }), 500

# ===============================================
# BIOMARKER ANALYSIS API ENDPOINTS
# ===============================================

@api_bp.route('/lab', methods=['POST'])
def analyze_biomarkers():
    """
    Biomarker analysis endpoint
    Analyzes lab test results and returns health assessment
    
    Request body:
        - health_issue: Type of health issue (diabetes, thyroid, cardiovascular)
        - biomarkers: Dictionary of biomarker values
        - user_id: User ID (optional, for saving results)
    
    Returns:
        JSON response with health assessment
    """
    try:
        data = request.get_json()
        
        # Validate input
        if not data or not all(k in data for k in ['health_issue', 'biomarkers']):
            return jsonify({
                'success': False,
                'message': 'Missing health_issue or biomarkers data'
            }), 400
        
        health_issue = data['health_issue']
        biomarkers = data['biomarkers']
        
        # Validate biomarkers
        if not biomarkers or len(biomarkers) < 1:
            return jsonify({
                'success': False,
                'message': 'Please provide at least one biomarker value'
            }), 400
        
        # Perform analysis
        analysis_result = biomarker_analyzer.analyze(health_issue, biomarkers)
        
        if not analysis_result['success']:
            return jsonify(analysis_result), 400
        
        # Save result to database if user is logged in
        user_id = data.get('user_id') or session.get('user_id')
        if user_id:
            biomarker_result = BiomarkerResult(
                user_id=user_id,
                health_issue=health_issue,
                biomarkers=biomarkers,
                health_status=analysis_result['health_status'],
                summary=analysis_result['summary'],
                details=analysis_result['details'],
                recommendations=analysis_result['recommendations']
            )
            db.session.add(biomarker_result)
            db.session.commit()
        
        return jsonify(analysis_result), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Analysis failed: {str(e)}'
        }), 500

# ===============================================
# HISTORY API ENDPOINTS
# ===============================================

@api_bp.route('/history/symptoms', methods=['GET'])
def get_symptom_history():
    """
    Get user's symptom check history
    
    Returns:
        JSON response with list of past symptom analyses
    """
    try:
        # Check if user is logged in
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'message': 'Not authenticated'
            }), 401
        
        # Get all symptom results for user
        results = SymptomResult.query.filter_by(user_id=session['user_id']).order_by(
            SymptomResult.created_at.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'results': [r.to_dict() for r in results]
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to retrieve history: {str(e)}'
        }), 500

@api_bp.route('/history/biomarkers', methods=['GET'])
def get_biomarker_history():
    """
    Get user's biomarker analysis history
    
    Returns:
        JSON response with list of past biomarker analyses
    """
    try:
        # Check if user is logged in
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'message': 'Not authenticated'
            }), 401
        
        # Get all biomarker results for user
        results = BiomarkerResult.query.filter_by(user_id=session['user_id']).order_by(
            BiomarkerResult.created_at.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'results': [r.to_dict() for r in results]
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to retrieve history: {str(e)}'
        }), 500
