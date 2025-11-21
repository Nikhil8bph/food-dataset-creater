from typing import List, Optional
from pathlib import Path
from .base import Agent
from ..state import ScrapeState
from .text_extraction import ollama_generate, extract_json_from_text


class ManagerAgent(Agent):
    name = "ManagerAgent"
    
    def __init__(self, db_backends: Optional[List[str]] = None):
        self.db_backends = db_backends or []
        self.prompt_template = self._load_prompt()
    
    def _load_prompt(self) -> str:
        try:
            with open("prompts/manager_prompt.txt", "r") as f:
                return f.read()
        except FileNotFoundError:
            return "Decide agents to run. Return JSON with run_crawler, run_text_extractor, run_merge, run_vector_store, run_mysql, run_query_agent"
    
    async def run(self, state: ScrapeState):
        has_url = bool(state.url)
        food_count = len(state.merged_foods) or len(state.text_foods)
        has_query = bool(state.user_query)
        
        prompt = self.prompt_template.format(
            user_task=state.user_task,
            has_url=has_url,
            food_count=food_count,
            has_query=has_query,
            db_backends=self.db_backends
        )
        
        state.log(f"{self.name}: Asking LLM for plan...")
        try:
            raw = ollama_generate(model=state.text_model, prompt=prompt)
            plan = extract_json_from_text(raw)
        except Exception as e:
            state.log(f"{self.name}: ❌ Manager JSON error: {e}")
            plan = {
                "run_crawler": has_url,
                "run_text_extractor": has_url,
                "run_merge": True,
                "run_vector_store": True,
                "run_mysql": "mysql" in self.db_backends,
                "run_sqlite": "sqlite" in self.db_backends,
                "run_query_agent": has_query,
            }
        
        defaults = {
            "run_crawler": has_url,
            "run_text_extractor": has_url,
            "run_merge": True,
            "run_vector_store": True,
            "run_mysql": "mysql" in self.db_backends,
            "run_sqlite": "sqlite" in self.db_backends,
            "run_query_agent": has_query,
        }
        for k, v in defaults.items():
            plan.setdefault(k, v)
        
        state.manager_plan = plan
        state.log(f"{self.name}: ✅ Plan: {plan}")
