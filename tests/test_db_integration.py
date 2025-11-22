import unittest
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.web.app import create_app
from src.database.db import db
from src.models.db_models import FoodItem, ScrapeTarget, AppConfig

class TestDBIntegration(unittest.TestCase):
    def setUp(self):
        # Configure app for testing with in-memory SQLite
        os.environ['DB_TYPE'] = 'sqlite'
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_add_url(self):
        target = ScrapeTarget(url="https://example.com", description="Test URL")
        db.session.add(target)
        db.session.commit()
        
        retrieved = ScrapeTarget.query.first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.url, "https://example.com")

    def test_add_food_item(self):
        item = FoodItem(
            name="Test Apple", 
            calories=52.0, 
            protein=0.3, 
            carbs=14.0, 
            fats=0.2,
            unit="100g"
        )
        db.session.add(item)
        db.session.commit()
        
        retrieved = FoodItem.query.filter_by(name="Test Apple").first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.calories, 52.0)

    def test_app_config(self):
        config = AppConfig(key="theme", value="dark")
        db.session.add(config)
        db.session.commit()
        
        retrieved = AppConfig.query.get("theme")
        self.assertEqual(retrieved.value, "dark")

if __name__ == '__main__':
    unittest.main()
