from app.agents.base_agent import BaseAgent
from app.graph.state import TravelPlannerState
from app.memory.memory_manager import MemoryManager
from app.utils.logger import logger
import re


class MemoryAgent(BaseAgent):
    def __init__(self, llm_router, memory_manager: MemoryManager):
        super().__init__(llm_router)
        self.memory_manager = memory_manager
        # simple built-in preference extraction

    async def run(self, state: TravelPlannerState) -> TravelPlannerState:
        session_id = state["session_id"]
        self.logger.debug("Loading session memory for %s", session_id)
        memory = await self.memory_manager.load_session_memory(session_id)
        state["conversation_history"] = memory.get("conversation_history", [])
        state["user_preferences"] = memory.get("user_preferences", {})
        state["status"].append({"step": "memory", "completed": True, "message": "Loaded session memory."})
        self.logger.debug("Memory loaded, extracting preferences")
        # tiny rule-based extractor
        text = state.get("user_query", "")
        prefs = {}
        if "vegetarian" in text.lower():
            prefs["vegetarian"] = True
        if "beach" in text.lower() or "beaches" in text.lower():
            prefs["beach"] = True
        if "adventure" in text.lower():
            prefs["adventure"] = True
        if prefs:
            state["user_preferences"].update(prefs)
        return state
