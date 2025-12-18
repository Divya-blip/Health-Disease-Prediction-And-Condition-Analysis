"""
Main Flask application file (app.py)
This is the entry point for the MediPredict application
Run this file to start the Flask server
"""

from flask import Flask
from config import config
from database import db, init_db
import os

def create_app(config_name=None):
    """
    Application factory pattern
    Creates and configures the Flask application
    
    Args:
        config_name (str): Configuration to use ('development', 'production', 'testing')
        
    Returns:
        Flask: Configured Flask application
    """
    # Create Flask instance
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app.config.from_object(config[config_name])
    
    # Ensure data directory exists
    data_dir = os.path.join(app.config['BASE_DIR'], 'data')
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"✓ Created data directory: {data_dir}")
    
    # Initialize database
    init_db(app)
    
    # Register blueprints (routes)
    from routes import main_bp, api_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)
    
    print("✓ Flask application created successfully")
    print(f"✓ Environment: {config_name}")
    print(f"✓ Debug mode: {app.config['DEBUG']}")
    
    return app

# Create the app instance
app = create_app()

# Error handlers
@app.errorhandler(404)
def not_found(error):
    """
    Handle 404 errors
    Returns JSON for API routes, HTML for page routes
    """
    from flask import request, jsonify, render_template
    
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'message': 'Endpoint not found'
        }), 404
    
    # For non-API routes, you could render a custom 404 page
    return render_template('index.html'), 404

@app.errorhandler(500)
def server_error(error):
    """
    Handle 500 errors
    """
    from flask import jsonify
    
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500

# Health check endpoint
@app.route('/health')
def health_check():
    """
    Simple health check endpoint to verify server is running
    """
    from flask import jsonify
    
    return jsonify({
        'status': 'healthy',
        'message': 'MediPredict API is running'
    }), 200

# CLI command to initialize database
@app.cli.command('init-db')
def init_db_command():
    """
    CLI command to initialize the database
    Run with: flask init-db
    """
    from database import create_tables
    
    with app.app_context():
        create_tables()
        print("✓ Database initialized successfully")

# CLI command to reset database
@app.cli.command('reset-db')
def reset_db_command():
    """
    CLI command to reset the database (WARNING: Deletes all data!)
    Run with: flask reset-db
    """
    from database import reset_database
    
    with app.app_context():
        confirm = input("⚠️  WARNING: This will delete all data! Continue? (yes/no): ")
        if confirm.lower() == 'yes':
            reset_database()
            print("✓ Database reset successfully")
        else:
            print("✗ Database reset cancelled")

# Main entry point
if __name__ == '__main__':
    """
    Run the Flask development server
    This runs when you execute: python app.py
    """
    print("\n" + "="*50)
    print("  MediPredict - AI Health Screening Platform")
    print("="*50 + "\n")
    
    # Get host and port from environment or use defaults
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    port = int(os.environ.get('FLASK_PORT', 5000))
    
    print(f"🚀 Starting server at http://{host}:{port}")
    print(f"📋 API endpoints available at http://{host}:{port}/api/v1")
    print(f"💊 Health check: http://{host}:{port}/health")
    print("\nPress CTRL+C to quit\n")
    
    # Run the app
    app.run(
        host=host,
        port=port,
        debug=app.config['DEBUG']
    )
