from app.services.llm_router import LLMRouter
from app.memory.memory_manager import MemoryManager
from app.services.tool_registry import ToolRegistry
from app.utils.logger import logger


# Module-singletons for dependency injection (simplified)
_llm_router: LLMRouter | None = None
_memory_manager: MemoryManager | None = None
_tool_registry: ToolRegistry | None = None


def get_llm_router() -> LLMRouter:
    global _llm_router
    if _llm_router is None:
        _llm_router = LLMRouter()
        logger.debug("LLM router singleton created")
    return _llm_router


def get_memory_manager() -> MemoryManager:
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
        logger.debug("In-memory MemoryManager singleton created")
    return _memory_manager


def get_tool_registry() -> ToolRegistry:
    global _tool_registry
    if _tool_registry is None:
        _tool_registry = ToolRegistry()
        logger.debug("ToolRegistry singleton created")
    return _tool_registry
