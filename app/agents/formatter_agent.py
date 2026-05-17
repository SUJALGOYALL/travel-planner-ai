from app.agents.base_agent import BaseAgent
from app.graph.state import TravelPlannerState
from app.utils.logger import logger


class FormatterAgent(BaseAgent):
    async def run(self, state: TravelPlannerState) -> TravelPlannerState:
        destination = state["intent_data"].get("destination", "Unknown destination")
        duration = state["intent_data"].get("duration_days", 0)
        travel_style = state["intent_data"].get("travel_style", "balanced")
        preferences = state["intent_data"].get("preferences", {}) or state.get("user_preferences", {})
        budget = state["budget_data"]
        research = state["research_data"]
        itinerary = state["itinerary_data"]

        formatted = {
            "title": f"{duration}-Day Travel Plan for {destination}",
            "subtitle": f"{destination} itinerary with approx. {budget.get('total_estimate', 0)} {budget.get('currency', '')} budget",
            "destination": destination,
            "duration_days": duration,
            "travel_style": travel_style,
            "preferences": preferences,
            "overview": research.get("destination_overview", "Overview unavailable."),
            "weather": research.get("weather", {}),
            "attractions": research.get("attractions", []),
            "local_insights": research.get("local_insights", []),
            "budget": budget,
            "itinerary": itinerary,
            "recommendations": [
                "Carry a reusable water bottle.",
                "Book a guided short tour for the most rewarding local experience.",
                "Keep a small buffer for local purchases and transportation."
            ],
            "resource_links": [
                "https://www.openstreetmap.org",
                "https://www.lonelyplanet.com",
                "https://www.tripadvisor.com"
            ],
        }
        state["final_response"] = formatted
        state["status"].append({"step": "formatter", "completed": True, "message": "Formatted final planner response."})
        return state
