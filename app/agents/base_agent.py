from abc import ABC, abstractmethod
from typing import Any
from app.utils.logger import logger
from app.graph.state import TravelPlannerState
from app.services.llm_router import LLMRouter
from app.utils.exceptions import PlannerError


class BaseAgent(ABC):
    def __init__(self, llm_router: LLMRouter):
        self.llm = llm_router
        self.logger = logger

    @abstractmethod
    async def run(self, state: TravelPlannerState) -> TravelPlannerState:
        raise NotImplementedError

    async def safe_run(self, state: TravelPlannerState) -> TravelPlannerState:
        try:
            self.logger.info("Running agent %s", self.__class__.__name__)
            return await self.run(state)
        except Exception as exc:
            self.logger.exception("Agent failure %s", self.__class__.__name__)
            state["errors"].append(str(exc))
            raise PlannerError(f"{self.__class__.__name__} failed: {exc}") from exc
