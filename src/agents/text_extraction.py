import requests
import json
from ..models import FoodNutrition
from .base import Agent
from ..state import ScrapeState
from pathlib import Path


def ollama_generate(model: str, prompt: str) -> str:
    payload = {"model": model, "prompt": prompt, "stream": False, "format": "json", "options": {"num_ctx": 32768}}
    resp = requests.post("http://localhost:11434/api/generate", json=payload, timeout=300)
    resp.raise_for_status()
    return resp.json().get("response", "")


def extract_json_from_text(s: str):
    s = s.strip()
    first_brace = s.find("{")
    first_bracket = s.find("[")
    candidates = [x for x in [first_brace, first_bracket] if x != -1]
    if not candidates:
        return json.loads(s)
    start = min(candidates)
    last_brace = s.rfind("}")
    last_bracket = s.rfind("]")
    end_candidates = [x for x in [last_brace, last_bracket] if x != -1]
    end = max(end_candidates) if end_candidates else len(s) - 1
    return json.loads(s[start : end + 1])


class TextExtractionAgent(Agent):
    name = "TextExtractionAgent"
    
    def __init__(self):
        self.extraction_instructions = self._load_instructions()
    
    def _load_instructions(self) -> str:
        try:
            with open("config/extraction_instructions.txt", "r") as f:
                return f.read()
        except FileNotFoundError:
            return "Extract food items with nutritional information. Return JSON."
    
    async def run(self, state: ScrapeState):
        if not state.page_markdown:
            state.log(f"{self.name}: ⚠️ No markdown available.")
            return
        
        state.log(f"{self.name}: Extracting foods using {state.text_model}")
        
        # Use more context with 32k
        markdown = state.page_markdown[:100000]
        state.log(f"{self.name}: Using {len(markdown)} chars")
        
        prompt = self.extraction_instructions + "\n\n" + markdown
        
        try:
            raw_resp = ollama_generate(model=state.text_model, prompt=prompt)
            if not raw_resp.strip():
                state.log(f"{self.name}: ❌ Empty response from LLM")
                return
            state.log(f"{self.name}: Response: {raw_resp[:300]}...")
            parsed = extract_json_from_text(raw_resp)
        except json.JSONDecodeError as e:
            state.log(f"{self.name}: ❌ JSON error: {e}")
            state.log(f"{self.name}: Response was: {raw_resp[:500] if 'raw_resp' in locals() else 'N/A'}")
            return
        except Exception as e:
            state.log(f"{self.name}: ❌ Text extraction error: {e}")
            return
        
        if isinstance(parsed, list):
            foods_raw = parsed
        elif isinstance(parsed, dict):
            foods_raw = parsed.get("foods", [])
        else:
            state.log(f"{self.name}: ⚠️ Unexpected JSON type: {type(parsed)}")
            foods_raw = []
        
        clean_foods = []
        for f in foods_raw:
            try:
                obj = FoodNutrition(**f)
                clean_foods.append(obj.model_dump())
            except Exception:
                continue
        
        state.text_foods = clean_foods
        state.log(f"{self.name}: ✅ Clean text foods: {len(clean_foods)}")
