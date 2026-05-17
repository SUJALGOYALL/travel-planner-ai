from fastapi import APIRouter, Depends, HTTPException, status
from app.utils.logger import logger
from typing import Dict, Any

from app.models.request_models import PlanTripRequest
from app.models.response_models import PlanTripResponse, PlannerStatus
from app.graph.workflow import WorkflowGraph
from app.graph.nodes import AgentNode
from app.graph.state import TravelPlannerState

from app.api.dependencies import (
    get_llm_router,
    get_memory_manager,
    get_tool_registry,
)

from app.agents.memory_agent import MemoryAgent
from app.agents.intent_agent import IntentAgent
from app.agents.research_agent import ResearchAgent
from app.agents.budget_agent import BudgetAgent
from app.agents.itinerary_agent import ItineraryAgent
from app.agents.formatter_agent import FormatterAgent

router = APIRouter()


@router.post("/plan-trip", response_model=PlanTripResponse)
async def plan_trip(
    req: PlanTripRequest,
    llm_router=Depends(get_llm_router),
    memory_manager=Depends(get_memory_manager),
    tools=Depends(get_tool_registry),
) -> PlanTripResponse:
    logger.info("Incoming plan-trip request: %s", req.session_id)

    initial_state: TravelPlannerState = {
        "session_id": req.session_id,
        "user_query": req.query,
        "conversation_history": [],
        "user_preferences": {},
        "intent_data": {},
        "research_data": {},
        "budget_data": {},
        "itinerary_data": {},
        "final_response": {},
        "errors": [],
        "status": [],
    }

    # instantiate agents with DI-provided services
    memory_agent = MemoryAgent(llm_router, memory_manager)
    intent_agent = IntentAgent(llm_router)
    research_agent = ResearchAgent(llm_router, tools)
    budget_agent = BudgetAgent(llm_router, tools)
    itinerary_agent = ItineraryAgent(llm_router, tools)
    formatter_agent = FormatterAgent(llm_router)

    async def memory_update_node(state: TravelPlannerState):
        # Persist last conversation and preferences into memory store
        try:
            # use memory_manager.persist_memory to persist a snapshot
            await memory_manager.persist_memory(state["session_id"], {"role": "system", "message": state["final_response"].get("overview", "")})
        except Exception as exc:
            logger.exception("Failed to persist memory: %s", exc)
            state["errors"].append(str(exc))
        return state

    nodes = {
        "memory_agent": AgentNode("memory_agent", memory_agent.safe_run),
        "intent_agent": AgentNode("intent_agent", intent_agent.safe_run),
        "research_agent": AgentNode("research_agent", research_agent.safe_run),
        "budget_agent": AgentNode("budget_agent", budget_agent.safe_run),
        "itinerary_agent": AgentNode("itinerary_agent", itinerary_agent.safe_run),
        "formatter_agent": AgentNode("formatter_agent", formatter_agent.safe_run),
        "memory_update": AgentNode("memory_update", memory_update_node),
    }

    graph = WorkflowGraph(nodes)

    try:
        final_state = await graph.run(initial_state)
    except Exception as exc:
        logger.exception("Workflow execution failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))

    # Build response
    status_list = [PlannerStatus(**s) for s in final_state.get("status", [])]
    response = PlanTripResponse(
        session_id=req.session_id,
        query=req.query,
        final_plan=final_state.get("final_response", {}),
        status=status_list,
        memory_snapshot=final_state.get("user_preferences", {}),
    )
    logger.info("Plan-trip completed for %s", req.session_id)
    return response
