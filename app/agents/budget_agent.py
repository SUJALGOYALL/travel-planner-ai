from app.agents.base_agent import BaseAgent
from app.graph.state import TravelPlannerState
from app.prompts.budget_prompt import BUDGET_TEMPLATE
from app.utils.logger import logger


class BudgetAgent(BaseAgent):
    def __init__(self, llm_router, tools):
        super().__init__(llm_router)
        self.tools = tools

    async def run(self, state: TravelPlannerState) -> TravelPlannerState:
        destination = state["intent_data"]["destination"]
        duration = state["intent_data"]["duration_days"]
        style = state["intent_data"]["travel_style"]
        prefs = state["user_preferences"]
        # simple hotel estimate using constants
        from app.config.constants import HOTEL_INDEX
        nightly = HOTEL_INDEX.get(style, HOTEL_INDEX.get("standard", 90))
        hotel_cost = nightly * duration
        food_cost = self.tools.cost.estimate_food_cost(duration, style)
        transport_cost = self.tools.cost.estimate_transport_cost(duration, prefs)
        activity_cost = self.tools.cost.estimate_activity_cost(duration, prefs)
        buffer_cost = self.tools.cost.emergency_buffer(hotel_cost, food_cost, transport_cost, activity_cost)
        total = hotel_cost + food_cost + transport_cost + activity_cost + buffer_cost
        state["budget_data"] = {
            "hotel": hotel_cost,
            "food": food_cost,
            "transportation": transport_cost,
            "activities": activity_cost,
            "emergency_buffer": buffer_cost,
            "total_estimate": total,
            "currency": state["intent_data"]["currency"],
        }
        state["status"].append({"step": "budget", "completed": True, "message": "Calculated deterministic budget."})
        return state
