from typing import TypedDict, List, Dict, Any

class TravelPlannerState(TypedDict):
    session_id: str
    user_query: str
    conversation_history: List[Dict[str, Any]]
    user_preferences: Dict[str, Any]
    intent_data: Dict[str, Any]
    research_data: Dict[str, Any]
    budget_data: Dict[str, Any]
    itinerary_data: Dict[str, Any]
    final_response: Dict[str, Any]
    errors: List[str]
    status: List[Dict[str, Any]]
