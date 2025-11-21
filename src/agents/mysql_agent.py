import os
from .base import Agent
from ..state import ScrapeState


class MySQLAgent(Agent):
    name = "MySQLAgent"
    
    async def run(self, state: ScrapeState):
        host = os.getenv("MYSQL_HOST")
        user = os.getenv("MYSQL_USER")
        password = os.getenv("MYSQL_PASSWORD")
        db_name = os.getenv("MYSQL_DATABASE")
        port = int(os.getenv("MYSQL_PORT", "3306"))
        
        if not (host and user and password and db_name):
            state.log(f"{self.name}: ⚠️ MySQL env vars not fully set, skipping.")
            return
        
        try:
            import pymysql
        except ImportError:
            state.log(f"{self.name}: ⚠️ pymysql not installed, skipping.")
            return
        
        if not state.merged_foods:
            state.log(f"{self.name}: ⚠️ No foods to save.")
            return
        
        conn = pymysql.connect(host=host, user=user, password=password, database=db_name, port=port, autocommit=True)
        cur = conn.cursor()
        
        count = 0
        for food in state.merged_foods:
            try:
                cur.execute("""
                    INSERT INTO foods (name, brand, category, description, serving_size, serving_unit)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    food.get("name"),
                    food.get("brand"),
                    food.get("category"),
                    food.get("description"),
                    food.get("serving_size", 100.0),
                    food.get("serving_unit", "g")
                ))
                food_id = cur.lastrowid
                
                cur.execute("""
                    INSERT INTO macronutrients (
                        food_id, calories, protein_g, carbs_g, fat_g,
                        fiber_g, sugar_g, saturated_fat_g, trans_fat_g, cholesterol_mg,
                        per_100_unit
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    food_id,
                    food.get("calories"),
                    food.get("protein_g"),
                    food.get("carbs_g"),
                    food.get("fat_g"),
                    food.get("fiber_g"),
                    food.get("sugar_g"),
                    food.get("saturated_fat_g"),
                    food.get("trans_fat_g"),
                    food.get("cholesterol_mg"),
                    food.get("serving_unit", "g")
                ))
                
                if any([food.get("vitamin_a_mcg"), food.get("vitamin_c_mg"), food.get("vitamin_d_mcg"),
                        food.get("calcium_mg"), food.get("iron_mg"), food.get("potassium_mg"), food.get("sodium_mg")]):
                    cur.execute("""
                        INSERT INTO micronutrients (
                            food_id, vitamin_a_mcg, vitamin_c_mg, vitamin_d_mcg,
                            calcium_mg, iron_mg, potassium_mg, sodium_mg, per_100_unit
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        food_id,
                        food.get("vitamin_a_mcg"),
                        food.get("vitamin_c_mg"),
                        food.get("vitamin_d_mcg"),
                        food.get("calcium_mg"),
                        food.get("iron_mg"),
                        food.get("potassium_mg"),
                        food.get("sodium_mg"),
                        food.get("serving_unit", "g")
                    ))
                
                cur.execute("""
                    INSERT INTO data_sources (
                        food_id, source_name, source_url, source_type, extraction_method, model_used
                    ) VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    food_id,
                    "Web Scraping",
                    state.url,
                    "scraped",
                    "ollama",
                    state.text_model
                ))
                
                count += 1
            except Exception as e:
                state.log(f"{self.name}: ❌ Error inserting {food.get('name')}: {e}")
        
        cur.close()
        conn.close()
        
        state.db_results["mysql"] = {"inserted": count}
        state.log(f"{self.name}: ✅ Inserted {count} foods into MySQL")
