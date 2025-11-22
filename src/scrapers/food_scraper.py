import asyncio
import json
from datetime import datetime
from typing import Optional

from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CrawlerRunConfig,
    CacheMode,
    LLMConfig,
    LLMExtractionStrategy,
)

from ..models import FoodDataset, FoodNutrition
from ..config import Settings


class FoodScraper:
    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
    
    async def scrape_food_data(
        self,
        target_url: Optional[str] = None,
        ollama_model: Optional[str] = None,
        extraction_instructions: Optional[str] = None,
        save_to_file: bool = True,
        output_prefix: Optional[str] = None,
    ) -> Optional[dict]:
        """
        Use Crawl4AI + Ollama to scrape a page and extract structured food nutrition data.
        
        Returns a dict in the shape: {"foods": [...]} or None on failure.
        """
        target_url = target_url or self.settings.DEFAULT_TARGET_URL
        ollama_model = ollama_model or self.settings.OLLAMA_MODEL
        extraction_instructions = extraction_instructions or self.settings.EXTRACTION_INSTRUCTIONS
        output_prefix = output_prefix or self.settings.OUTPUT_PREFIX

        print(f"[{datetime.now().strftime('%H:%M:%S')}] 🚀 Starting Web Scraping Agent...")
        print(f"[{datetime.now().strftime('%H:%M:%S')}] 🤖 Model: {ollama_model}")
        print(f"[{datetime.now().strftime('%H:%M:%S')}] 🌐 URL:   {target_url}")

        # Browser configuration
        browser_config = BrowserConfig(
            headless=self.settings.HEADLESS,
            verbose=self.settings.VERBOSE,
        )

        # LLM configuration
        llm_config = LLMConfig(
            provider=f"ollama/{ollama_model}",
            api_token="",
            temperature=self.settings.TEMPERATURE,
        )

        # Extraction strategy
        extraction_strategy = LLMExtractionStrategy(
            llm_config=llm_config,
            schema=FoodDataset.model_json_schema(),
            extraction_type="schema",
            instruction=extraction_instructions,
        )

        # Crawler config
        run_config = CrawlerRunConfig(
            extraction_strategy=extraction_strategy,
            cache_mode=CacheMode.BYPASS,
        )

        try:
            async with AsyncWebCrawler(config=browser_config) as crawler:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] 🌐 Crawling page...")
                result = await crawler.arun(
                    url=target_url,
                    config=run_config,
                )

                if not result.success:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ Crawl failed: {result.error_message}")
                    return None

                print(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ Crawl successful!")
                print(f"[{datetime.now().strftime('%H:%M:%S')}] 📄 Title: {result.metadata.get('title', 'N/A')}")

                if not result.extracted_content:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ No structured data returned")
                    return None

                # Parse JSON from LLM
                try:
                    raw = json.loads(result.extracted_content)
                except json.JSONDecodeError as e:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ JSON decode error: {e}")
                    print("Raw extracted_content (first 500 chars):")
                    print(result.extracted_content[:500])
                    return None

                # Normalize to {"foods": [...]} shape
                if isinstance(raw, list):
                    foods = raw
                    extracted_data = {"foods": foods}
                elif isinstance(raw, dict):
                    foods = raw.get("foods", [])
                    extracted_data = raw if "foods" in raw else {"foods": foods}
                else:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ Unexpected JSON type:", type(raw))
                    return None

                print(f"[{datetime.now().strftime('%H:%M:%S')}] 🍎 Extracted {len(foods)} food items")

                # Validate against Pydantic model
                try:
                    dataset = FoodDataset(foods=[FoodNutrition(**f) for f in foods])
                    extracted_data = {"foods": [item.model_dump() for item in dataset.foods]}
                    
                    # Save to Database
                    try:
                        from ..database.db import db
                        from ..models.db_models import FoodItem
                        from flask import current_app
                        
                        # Check if we are in a Flask app context
                        if current_app:
                            with current_app.app_context():
                                for item in dataset.foods:
                                    food_item = FoodItem(
                                        name=item.name,
                                        calories=item.calories,
                                        protein=item.protein,
                                        carbs=item.carbs,
                                        fats=item.fats,
                                        unit=item.unit,
                                        source_url=target_url
                                    )
                                    db.session.add(food_item)
                                db.session.commit()
                                print(f"[{datetime.now().strftime('%H:%M:%S')}] 💾 Saved {len(dataset.foods)} items to Database")
                        else:
                             print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ No Flask context, skipping DB save")

                    except ImportError:
                         print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ DB modules not found, skipping DB save")
                    except Exception as e:
                        print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ DB Save Error: {e}")

                except Exception as e:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ Pydantic validation error:", e)

                # Save to file
                if save_to_file:
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"{self.settings.DATA_DIR}/{output_prefix}_{ts}.json"
                    with open(filename, "w", encoding="utf-8") as f:
                        json.dump(extracted_data, f, indent=2, ensure_ascii=False)
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] 💾 Saved to: {filename}")

                # Print preview
                if foods:
                    print("\n📊 Sample (first 3 items):")
                    for food in foods[:3]:
                        try:
                            print(
                                f"  • {food['name']}: {food['calories']} kcal, "
                                f"P:{food['protein']} g, C:{food['carbs']} g, F:{food['fats']} g"
                            )
                        except Exception:
                            print("  •", food)

                return extracted_data

        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ Error:", e)
            return None