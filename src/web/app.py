from flask import Flask
from ..database.db import DatabaseManager
from ..config import Settings
import os

def create_app():
    app = Flask(__name__, 
                template_folder='../../templates',
                static_folder='../../static')
    
    # Initialize Settings
    settings = Settings()
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    
    # Initialize Database
    DatabaseManager.init_db(app)
    
    # Register Blueprints
    from .routes import main_bp, api_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    return app
