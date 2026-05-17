from pydantic import BaseModel
from typing import Dict, Any, List

class WeatherData(BaseModel):
    source: str
    temperature_c: float
    description: str
    forecast: List[Dict[str, Any]]

class SearchResult(BaseModel):
    query: str
    summaries: List[Dict[str, Any]]

class WikipediaSummary(BaseModel):
    title: str
    extract: str
    url: str

class CurrencyRate(BaseModel):
    base: str
    target: str
    rate: float
    converted_amount: float

class HotelEstimate(BaseModel):
    category: str
    nightly_rate: float
    total_cost: float

class TravelTimeEstimate(BaseModel):
    mode: str
    duration_minutes: int
    notes: str

class RestaurantRecommendation(BaseModel):
    name: str
    cuisine: str
    dietary_options: List[str]
    description: str
