from dotenv import load_dotenv
from src.orchestrator import run_agentic_pipeline
from src.config import Settings

load_dotenv('config/.env')

settings = Settings()

# Query example
state = run_agentic_pipeline(
    url="https://en.wikipedia.org/wiki/List_of_foods",
    user_query="Find me high-protein foods under 200 calories",
    db_backends=["mysql"],
    text_model=settings.OLLAMA_MODEL,
)

print(f"\n✅ Found {len(state.query_results)} matching foods:")
for food in state.query_results[:10]:
    print(f"  - {food['name']}: {food['calories']} kcal, {food['protein']}g protein ({food['unit']})")
