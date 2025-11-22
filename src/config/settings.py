import os
import json
import csv
from pathlib import Path
from typing import Optional, List


class Settings:
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
    
    def _load_config(self, config_path: str) -> dict:
        path = Path(config_path)
        if path.exists():
            with open(path, 'r') as f:
                return json.load(f)
        return {}
    
    # Ollama Configuration
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "granite4")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    @property
    def urls(self) -> List[str]:
        file_path = self.config.get("urls_file", "urls.csv")
        try:
            with open(file_path, 'r') as f:
                reader = csv.DictReader(f)
                return [row['url'] for row in reader]
        except (FileNotFoundError, KeyError):
            return ["https://en.wikipedia.org/wiki/List_of_foods"]
    
    @property
    def extraction_instructions(self) -> str:
        file_path = self.config.get("extraction_instructions_file", "extraction_instructions.txt")
        try:
            with open(file_path, 'r') as f:
                return f.read()
        except FileNotFoundError:
            return "Extract food items with their nutritional information including name, calories per 100g/100ml, protein, carbohydrates, and fats."
    
    @property
    def data_dir(self) -> str:
        return self.config.get("data_dir", "data")

    # Database Settings
    DB_TYPE: str = os.getenv("DB_TYPE", "sqlite")
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: str = os.getenv("DB_PORT", "3306")
    DB_NAME: str = os.getenv("DB_NAME", "food_db")
    
    # File Output Settings
    OUTPUT_PREFIX: str = "food_data"
    
    # Browser Settings
    HEADLESS: bool = True
    VERBOSE: bool = True
    
    # LLM Settings
    TEMPERATURE: float = 0.2
    
    # Backward compatibility
    @property
    def DEFAULT_TARGET_URL(self) -> str:
        return self.urls[0] if self.urls else "https://en.wikipedia.org/wiki/List_of_foods"
    
    @property
    def EXTRACTION_INSTRUCTIONS(self) -> str:
        return self.extraction_instructions
    
    @property
    def DATA_DIR(self) -> str:
        return self.data_dir