from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..state import ScrapeState


class Agent:
    name = "BaseAgent"
    
    async def run(self, state: "ScrapeState"):
        raise NotImplementedError
