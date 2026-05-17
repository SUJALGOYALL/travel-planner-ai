from typing import Dict, Any
from app.utils.logger import logger


class MemoryManager:
    """A tiny in-memory memory manager for simple projects/tests.

    Stores conversation history and preferences in a dict.
    """

    def __init__(self):
        self._store: Dict[str, Dict[str, Any]] = {}
        logger.info("In-memory MemoryManager initialized")

    async def load_session_memory(self, session_id: str) -> Dict[str, Any]:
        return self._store.setdefault(session_id, {"conversation_history": [], "user_preferences": {}})

    async def persist_memory(self, session_id: str, conversation: Dict[str, Any], preferences: Dict[str, Any] = None):
        entry = self._store.setdefault(session_id, {"conversation_history": [], "user_preferences": {}})
        entry["conversation_history"].append(conversation)
        if preferences:
            entry["user_preferences"].update(preferences)
