from typing import Any, Callable
from app.graph.state import TravelPlannerState

class AgentNode:
    def __init__(self, name: str, handler: Callable[[TravelPlannerState], Any]):
        self.name = name
        self.handler = handler

    async def execute(self, state: TravelPlannerState) -> TravelPlannerState:
        return await self.handler(state)
