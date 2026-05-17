from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class IntentOutput(BaseModel):
    destination: str
    duration_days: int
    budget: float
    currency: str
    travel_style: str
    preferences: Dict[str, Any]

class ResearchOutput(BaseModel):
    destination_overview: str
    weather: Dict[str, Any]
    attractions: List[Dict[str, Any]]
    local_insights: List[str]

class BudgetOutput(BaseModel):
    hotel: float
    food: float
    transportation: float
    activities: float
    emergency_buffer: float
    total_estimate: float
    currency: str

class ItineraryDay(BaseModel):
    day: int
    summary: str
    activities: List[str]
    meals: List[str]
    transit_notes: str

class ItineraryOutput(BaseModel):
    days: List[ItineraryDay]
    recommendations: List[str]

class FormatterOutput(BaseModel):
    title: str
    subtitle: str
    overview: str
    budget: BudgetOutput
    itinerary: ItineraryOutput
    resource_links: List[str]

class ToolResult(BaseModel):
    name: str
    success: bool
    output: Optional[Dict[str, Any]] = None
