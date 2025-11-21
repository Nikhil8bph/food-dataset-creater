import nest_asyncio
from dotenv import load_dotenv
from src.config import Settings
from src.orchestrator import run_agentic_pipeline

load_dotenv('config/.env')
nest_asyncio.apply()


def main():
    settings = Settings(config_path="config/config.json")
    
    urls = settings.urls
    db_backends = settings.config.get("db_backends", ["mysql"])
    
    for url in urls:
        print(f"\n🚀 Processing: {url}")
        state = run_agentic_pipeline(
            url=url,
            user_query=None,
            db_backends=db_backends,
            text_model=settings.OLLAMA_MODEL,
        )
        
        print(f"\n✅ Scraped {len(state.merged_foods)} foods")
        if state.db_results:
            print(f"📊 DB Results: {state.db_results}")
    
    return state


if __name__ == "__main__":
    result = main()
    print("\n🎉 Pipeline completed!")