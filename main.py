import asyncio
import nest_asyncio
from dotenv import load_dotenv
from src.scrapers import FoodScraper
from src.config import Settings
from src.utils import OllamaSetup

# Load environment variables
load_dotenv('config/.env')

# Allow asyncio.run inside Jupyter if needed
nest_asyncio.apply()


async def main():
    """Main entry point for the food scraping application"""
    # Initialize settings
    settings = Settings()
    
    # Setup Ollama (optional - comment out if already running)
    # OllamaSetup.start_ollama_server()
    # OllamaSetup.pull_model(settings.OLLAMA_MODEL)
    
    # Initialize scraper
    scraper = FoodScraper(settings)
    
    # Run scraping
    result = await scraper.scrape_food_data()
    
    if result:
        print(f"\n✅ Successfully scraped {len(result.get('foods', []))} food items")
        return result
    else:
        print("\n❌ Scraping failed")
        return None


def run_scraper():
    """Synchronous wrapper for running the scraper"""
    return asyncio.run(main())


if __name__ == "__main__":
    data = run_scraper()
    if data:
        print("\n🎉 Scraping completed successfully!")
    else:
        print("\n💥 Scraping failed!")