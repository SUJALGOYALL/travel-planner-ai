from app.config.constants import FOOD_RATES, TRANSPORT_RATES
from math import ceil
from app.utils.logger import logger


class CostCalculator:
    def estimate_food_cost(self, nights: int, travel_style: str) -> float:
        rate = FOOD_RATES.get(travel_style, FOOD_RATES.get("standard", 25))
        # assume 3 meals per day
        total = rate * 3 * nights
        logger.debug("Food cost estimate: nights=%s style=%s total=%s", nights, travel_style, total)
        return float(ceil(total))

    def estimate_transport_cost(self, nights: int, preferences: dict) -> float:
        # simple model: per-day local transport cost
        mode = preferences.get("preferred_transport", "public")
        rate = TRANSPORT_RATES.get(mode, TRANSPORT_RATES.get("public", 10))
        total = rate * nights
        logger.debug("Transport cost estimate: nights=%s mode=%s total=%s", nights, mode, total)
        return float(ceil(total))

    def estimate_activity_cost(self, nights: int, preferences: dict) -> float:
        # activities depend on style and preferences
        base = 10 * nights
        if preferences.get("adventure"):
            base += 20 * nights
        if preferences.get("luxury"):
            base += 30 * nights
        logger.debug("Activity cost estimate: nights=%s prefs=%s total=%s", nights, preferences, base)
        return float(ceil(base))

    def emergency_buffer(self, hotel_cost: float, food: float, transport: float, activities: float) -> float:
        subtotal = hotel_cost + food + transport + activities
        buffer = max(50, subtotal * 0.1)
        logger.debug("Emergency buffer calculated: subtotal=%s buffer=%s", subtotal, buffer)
        return float(ceil(buffer))
