from datetime import timedelta

DEFAULT_SESSION_TIMEOUT = timedelta(hours=6)
SERVICE_NAME = "travel_planner_ai"
WEATHER_API_BASE = "https://api.openweathermap.org/data/2.5"
DUCKDUCKGO_SEARCH = "https://api.duckduckgo.com"
WIKIPEDIA_API = "https://en.wikipedia.org/api/rest_v1/page/summary"
CURRENCY_BASE = "https://api.exchangerate.host/latest"
HOTEL_INDEX = {
    "budget": 40,
    "standard": 90,
    "premium": 180,
    "luxury": 320,
}
TRANSPORT_RATES = {
    "public": 10,
    "rideshare": 25,
    "rental": 50,
}
FOOD_RATES = {
    "budget": 12,
    "standard": 25,
    "luxury": 55,
}
