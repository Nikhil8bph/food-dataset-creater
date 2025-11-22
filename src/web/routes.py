from flask import Blueprint, render_template, jsonify, request, current_app
from ..models.db_models import FoodItem, AppConfig, ScrapeTarget
from ..database.db import db
from ..scrapers.food_scraper import FoodScraper
from ..config import Settings
import threading
import asyncio
import subprocess
import json
from datetime import datetime

main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)

def run_async_scraper(target_url, model):
    """Helper to run async scraper in a thread"""
    scraper = FoodScraper()
    # We need to push the app context if we want the scraper to save to DB
    # But here we are in a new thread, so we need to pass the app or handle context carefully.
    # Since FoodScraper checks for current_app, we might need to wrap it.
    # For simplicity in this MVP, we'll rely on the scraper's internal check or pass context if needed.
    # Actually, FoodScraper uses `current_app` which is thread-local. 
    # We need to use `app.app_context()` in the thread.
    
    # This is a bit tricky with Flask + Asyncio + Threads. 
    # Ideally we'd use Celery, but for this local tool:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(scraper.scrape_food_data(target_url=target_url, ollama_model=model))
    loop.close()

@main_bp.route('/')
def dashboard():
    # Pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Get stats
    total_items = FoodItem.query.count()
    
    # Get paginated items
    pagination = FoodItem.query.order_by(FoodItem.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('dashboard.html', 
                           total_items=total_items, 
                           pagination=pagination,
                           per_page=per_page)

@main_bp.route('/settings')
def settings_page():
    # Get settings from DB or defaults
    settings = Settings()
    db_type = settings.DB_TYPE
    ollama_model = settings.OLLAMA_MODEL
    
    # Fetch available Ollama models
    models = []
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')[1:] # Skip header
            for line in lines:
                if line:
                    models.append(line.split()[0])
    except Exception as e:
        print(f"Error fetching models: {e}")
        
    return render_template('settings.html', 
                           db_type=db_type, 
                           current_model=ollama_model,
                           available_models=models)

@main_bp.route('/urls')
def urls_page():
    targets = ScrapeTarget.query.all()
    return render_template('urls.html', targets=targets)

# API Endpoints

@api_bp.route('/scrape', methods=['POST'])
def trigger_scrape():
    data = request.json or {}
    url = data.get('url')
    model = data.get('model')
    
    # Start scraping in background thread
    app = current_app._get_current_object()
    
    def scrape_worker(app, url, model):
        with app.app_context():
            if url:
                # Scrape specific URL
                print(f"Scraping single URL: {url}")
                run_async_scraper(url, model)
            else:
                # Scrape all active targets
                targets = ScrapeTarget.query.filter_by(is_active=True).all()
                print(f"Found {len(targets)} active targets to scrape")
                for target in targets:
                    print(f"Scraping target: {target.url}")
                    run_async_scraper(target.url, model)
                    # Update last_scraped_at
                    target.last_scraped_at = datetime.utcnow()
                    db.session.commit()
            
    thread = threading.Thread(target=scrape_worker, args=(app, url, model))
    thread.start()
    
    return jsonify({"status": "started", "message": "Scraping started in background"})

@api_bp.route('/data')
def get_data():
    items = FoodItem.query.order_by(FoodItem.created_at.desc()).all()
    return jsonify({"data": [item.to_dict() for item in items]})

@api_bp.route('/urls', methods=['POST'])
def add_url():
    data = request.json
    url = data.get('url')
    if not url:
        return jsonify({"error": "URL is required"}), 400
        
    target = ScrapeTarget(url=url, description=data.get('description'))
    try:
        db.session.add(target)
        db.session.commit()
        return jsonify({"success": True, "id": target.id})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@api_bp.route('/urls/<int:id>', methods=['DELETE'])
def delete_url(id):
    target = ScrapeTarget.query.get_or_404(id)
    db.session.delete(target)
    db.session.commit()
    return jsonify({"success": True})

@api_bp.route('/ollama/models')
def get_ollama_models():
    models = []
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')[1:]
            for line in lines:
                if line:
                    models.append(line.split()[0])
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    return jsonify({"models": models})

@api_bp.route('/data/<int:id>', methods=['DELETE'])
def delete_food_item(id):
    item = FoodItem.query.get_or_404(id)
    try:
        db.session.delete(item)
        db.session.commit()
        return jsonify({"success": True})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@api_bp.route('/data/<int:id>', methods=['PUT'])
def update_food_item(id):
    item = FoodItem.query.get_or_404(id)
    data = request.json
    
    try:
        item.name = data.get('name', item.name)
        item.calories = float(data.get('calories', item.calories))
        item.protein = float(data.get('protein', item.protein))
        item.carbs = float(data.get('carbs', item.carbs))
        item.fats = float(data.get('fats', item.fats))
        item.unit = data.get('unit', item.unit)
        
        db.session.commit()
        return jsonify({"success": True})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
