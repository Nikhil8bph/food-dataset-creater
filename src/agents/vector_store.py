from typing import List
from .base import Agent
from ..state import ScrapeState


class VectorStoreAgent(Agent):
    name = "VectorStoreAgent"
    
    @staticmethod
    def _food_to_vector(f: dict) -> List[float]:
        return [
            float(f.get("calories", 0.0)),
            float(f.get("protein", 0.0)),
            float(f.get("carbs", 0.0)),
            float(f.get("fats", 0.0)),
        ]
    
    async def run(self, state: ScrapeState):
        if not state.merged_foods:
            state.log(f"{self.name}: ⚠️ No foods to vectorize.")
            return
        
        vectors = [self._food_to_vector(f) for f in state.merged_foods]
        
        state.vectors = vectors
        state.vector_foods = state.merged_foods.copy()
        state.log(f"{self.name}: ✅ Built vector memory for {len(vectors)} foods")
