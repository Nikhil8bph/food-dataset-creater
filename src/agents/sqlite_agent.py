import sqlite3
from pathlib import Path
from .base import Agent
from ..state import ScrapeState


class SQLiteAgent(Agent):
    name = "SQLiteAgent"
    
    async def run(self, state: ScrapeState):
        if not state.final_foods:
            state.log(f"{self.name}: ⚠️ No foods to insert.")
            return
        
        db_path = state.config.get("sqlite_db_path", "database/food.db")
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS foods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                brand TEXT,
                category TEXT,
                description TEXT,
                serving_size REAL,
                serving_unit TEXT,
                calories REAL NOT NULL,
                protein_g REAL NOT NULL,
                carbs_g REAL NOT NULL,
                fat_g REAL NOT NULL,
                fiber_g REAL,
                sugar_g REAL,
                saturated_fat_g REAL,
                trans_fat_g REAL,
                cholesterol_mg REAL,
                sodium_mg REAL,
                vitamin_a_mcg REAL,
                vitamin_c_mg REAL,
                vitamin_d_mcg REAL,
                calcium_mg REAL,
                iron_mg REAL,
                potassium_mg REAL,
                source_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        for food in state.final_foods:
            cursor.execute("""
                INSERT INTO foods (
                    name, brand, category, description, serving_size, serving_unit,
                    calories, protein_g, carbs_g, fat_g, fiber_g, sugar_g,
                    saturated_fat_g, trans_fat_g, cholesterol_mg, sodium_mg,
                    vitamin_a_mcg, vitamin_c_mg, vitamin_d_mcg, calcium_mg,
                    iron_mg, potassium_mg, source_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                food.get("name"), food.get("brand"), food.get("category"),
                food.get("description"), food.get("serving_size", 100),
                food.get("serving_unit", "g"), food.get("calories"),
                food.get("protein_g"), food.get("carbs_g"), food.get("fat_g"),
                food.get("fiber_g"), food.get("sugar_g"), food.get("saturated_fat_g"),
                food.get("trans_fat_g"), food.get("cholesterol_mg"), food.get("sodium_mg"),
                food.get("vitamin_a_mcg"), food.get("vitamin_c_mg"), food.get("vitamin_d_mcg"),
                food.get("calcium_mg"), food.get("iron_mg"), food.get("potassium_mg"),
                food.get("source_url")
            ))
        
        conn.commit()
        conn.close()
        
        state.log(f"{self.name}: ✅ Inserted {len(state.final_foods)} foods into {db_path}")
