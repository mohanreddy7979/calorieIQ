import os
from flask import Flask, redirect, url_for
from flask_login import LoginManager
from database.connection import init_db
from routes.auth import auth_bp, get_user_by_id
from routes.dashboard import dashboard_bp
from routes.analysis import analysis_bp
from routes.bmi import bmi_bp

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'calorie_tracker_secret_128937')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB limit
    
    # Initialize Database
    try:
        init_db()
        print("Database initialized successfully.")
    except Exception as e:
        print(f"Error initializing database: {e}")
        
    # Setup Flask-Login
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    login_manager.init_app(app)
    
    @login_manager.user_loader
    def load_user(user_id):
        return get_user_by_id(user_id)
        
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(bmi_bp)
    
    # Default landing redirection
    @app.route('/')
    def index():
        return redirect(url_for('dashboard.view_dashboard'))
        
    # Ensure static upload directory exists
    os.makedirs(os.path.join(app.root_path, 'static', 'uploads'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'models'), exist_ok=True)
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='localhost', port=5000, debug=True)
