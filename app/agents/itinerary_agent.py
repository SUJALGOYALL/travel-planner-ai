from app.agents.base_agent import BaseAgent
from app.graph.state import TravelPlannerState
from app.models.agent_models import ItineraryOutput, ItineraryDay
from app.utils.logger import logger


class ItineraryAgent(BaseAgent):
    def __init__(self, llm_router, tools):
        super().__init__(llm_router)
        self.tools = tools

    async def run(self, state: TravelPlannerState) -> TravelPlannerState:
        duration = state["intent_data"]["duration_days"]
        destination = state["intent_data"]["destination"]
        weather = state["research_data"]["weather"]
        attractions = state["research_data"]["attractions"][:5]
        recommendations = []
        days = []
        for day in range(1, max(2, duration) + 1):
            # simple transit notes without TravelTimeTool
            transit_notes = "Typical local transit 20-40 mins depending on distance"
            meal_suggestion = ["Breakfast at a local café", "Lunch near the main square", "Dinner with sunset views"]
            activity = attractions[(day - 1) % len(attractions)] if attractions else {"title": "Explore the city"}
            activity_title = activity.get('title') if isinstance(activity, dict) else str(activity)
            days.append(
                ItineraryDay(
                    day=day,
                    summary=f"Explore {activity_title} with weather around {weather.get('temperature_c','N/A')}°C.",
                    activities=[f"Visit {activity_title}", "Local cultural walk", "Market exploration"],
                    meals=meal_suggestion,
                    transit_notes=transit_notes,
                )
            )
        state["itinerary_data"] = {
            "days": [day.dict() for day in days],
            "recommendations": ["Carry a reusable water bottle", "Book a guided short tour for best value."],
        }
        state["status"].append({"step": "itinerary", "completed": True, "message": "Generated day-wise itinerary."})
        return state
