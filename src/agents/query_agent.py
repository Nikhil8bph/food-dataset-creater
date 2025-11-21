import math
from typing import Dict, Any
from .base import Agent
from ..state import ScrapeState
from .text_extraction import ollama_generate, extract_json_from_text


class QueryAgent(Agent):
    name = "QueryAgent"
    
    def __init__(self):
        self.prompt_template = self._load_prompt()
    
    def _load_prompt(self) -> str:
        try:
            with open("prompts/query_parse_prompt.txt", "r") as f:
                return f.read()
        except FileNotFoundError:
            return "Parse nutrition query into JSON filters with min/max for protein, calories, carbs, fats"
    
    @staticmethod
    def _match(food: dict, cfg: Dict[str, Any]) -> bool:
        cals = float(food.get("calories", 0.0))
        prot = float(food.get("protein", 0.0))
        carbs = float(food.get("carbs", 0.0))
        fats = float(food.get("fats", 0.0))
        
        def check(v, min_k, max_k):
            mn = cfg.get(min_k)
            mx = cfg.get(max_k)
            if mn is not None and v < mn:
                return False
            if mx is not None and v > mx:
                return False
            return True
        
        return (
            check(cals, "min_calories", "max_calories")
            and check(prot, "min_protein", "max_protein")
            and check(carbs, "min_carbs", "max_carbs")
            and check(fats, "min_fats", "max_fats")
        )
    
    async def run(self, state: ScrapeState):
        if not state.user_query:
            state.log(f"{self.name}: ⚠️ No user query, skipping.")
            return
        if not state.merged_foods:
            state.log(f"{self.name}: ⚠️ No foods loaded, cannot answer.")
            return
        
        state.log(f"{self.name}: Parsing query with {state.text_model}")
        
        prompt = self.prompt_template + f"\n\nUser query:\n{state.user_query}"
        
        try:
            raw = ollama_generate(model=state.text_model, prompt=prompt)
            cfg = extract_json_from_text(raw)
        except Exception as e:
            state.log(f"{self.name}: ❌ Query parse error: {e}")
            return
        
        for k in ["min_protein", "max_protein", "min_calories", "max_calories", "min_carbs", "max_carbs", "min_fats", "max_fats"]:
            v = cfg.get(k)
            if v is not None:
                try:
                    cfg[k] = float(v)
                except Exception:
                    cfg[k] = None
        
        sort_by = cfg.get("sort_by")
        sort_order = cfg.get("sort_order") or "desc"
        
        filtered = [f for f in state.merged_foods if self._match(f, cfg)]
        
        if sort_by in ("protein", "calories", "carbs", "fats"):
            reverse = sort_order.lower() == "desc"
            filtered.sort(key=lambda f: float(f.get(sort_by, 0.0)), reverse=reverse)
        
        top_n = filtered[:20]
        state.query_results = top_n
        state.log(f"{self.name}: ✅ Found {len(filtered)} matching foods, returning top {len(top_n)}")
