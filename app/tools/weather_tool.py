import httpx
from app.config.constants import WEATHER_API_BASE
from app.config.settings import settings
from app.models.tool_models import WeatherData
from app.utils.logger import logger


class WeatherTool:
    async def get_current_weather(self, location: str) -> WeatherData:
        params = {
            "q": location,
            "appid": settings.openweather_api_key,
            "units": "metric",
        }
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(f"{WEATHER_API_BASE}/weather", params=params)
                response.raise_for_status()
                data = response.json()
            logger.debug("Weather data fetched for %s", location)
            return WeatherData(
                source="OpenWeatherMap",
                temperature_c=data["main"]["temp"],
                description=data["weather"][0]["description"],
                forecast=[{"day": "today", "description": data["weather"][0]["description"], "temperature": data["main"]["temp"]}],
            )
        except httpx.HTTPStatusError as exc:
            logger.warning("Weather API HTTP error for %s: %s", location, exc)
        except Exception as exc:
            logger.warning("Weather API request failed for %s: %s", location, exc)

        # Fallback weather data to keep workflow resilient
        logger.info("Returning fallback weather data for %s", location)
        return WeatherData(
            source="OpenWeatherMap-fallback",
            temperature_c=25.0,
            description="Unavailable (fallback)",
            forecast=[{"day": "today", "description": "Unavailable", "temperature": 25.0}],
        )

    async def get_forecast(self, location: str):
        params = {
            "q": location,
            "appid": settings.openweather_api_key,
            "units": "metric",
        }
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(f"{WEATHER_API_BASE}/forecast", params=params)
            response.raise_for_status()
            data = response.json()
        logger.debug("Forecast data fetched for %s", location)
        return data
