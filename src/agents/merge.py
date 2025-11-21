from .base import Agent
from ..state import ScrapeState


class MergeAgent(Agent):
    name = "MergeAgent"
    
    async def run(self, state: ScrapeState):
        state.log(f"{self.name}: Merging text + image foods")
        
        merged = []
        seen = set()
        
        def add(items):
            for f in items:
                try:
                    key = (f.get("name", "").strip().lower(), f.get("unit", "").strip().lower())
                    if key[0] and key not in seen:
                        seen.add(key)
                        merged.append(f)
                    elif not key[0]:
                        merged.append(f)
                except Exception:
                    merged.append(f)
        
        add(state.text_foods)
        add(state.image_foods)
        
        state.merged_foods = merged
        state.log(f"{self.name}: ✅ Final merged foods: {len(merged)}")
