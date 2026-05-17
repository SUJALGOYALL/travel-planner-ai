from app.tools.weather_tool import WeatherTool
from app.tools.wikipedia_tool import WikipediaTool
from app.tools.cost_calculator import CostCalculator
from app.tools.currency_tool import CurrencyTool


class ToolRegistry:
    def __init__(self):
        self.weather = WeatherTool()
        self.wikipedia = WikipediaTool()
        self.cost = CostCalculator()
        self.currency = CurrencyTool()
