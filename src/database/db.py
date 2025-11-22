from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import os

db = SQLAlchemy()

class DatabaseManager:
    @staticmethod
    def init_db(app):
        """Initialize the database with the Flask app"""
        # Default to SQLite if not configured
        db_type = os.getenv("DB_TYPE", "sqlite")
        
        if db_type == "mysql":
            # MySQL configuration
            user = os.getenv("DB_USER", "root")
            password = os.getenv("DB_PASSWORD", "")
            host = os.getenv("DB_HOST", "localhost")
            port = os.getenv("DB_PORT", "3306")
            db_name = os.getenv("DB_NAME", "food_db")
            app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{user}:{password}@{host}:{port}/{db_name}"
        else:
            # SQLite configuration
            db_path = os.path.join(app.instance_path, 'food.db')
            os.makedirs(app.instance_path, exist_ok=True)
            app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
        
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        db.init_app(app)
        
        with app.app_context():
            # Import models to ensure they are registered with SQLAlchemy
            from ..models.db_models import FoodItem, AppConfig, ScrapeTarget
            db.create_all()
            print(f"Database initialized: {db_type}")

    @staticmethod
    def check_connection():
        try:
            db.session.execute(text('SELECT 1'))
            return True
        except Exception as e:
            print(f"Database connection failed: {e}")
            return False
