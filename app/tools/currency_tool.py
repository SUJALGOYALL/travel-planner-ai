import httpx
from app.config.constants import CURRENCY_BASE
from app.models.tool_models import CurrencyRate
from app.utils.logger import logger


class CurrencyTool:
    async def convert_currency(self, amount: float, base: str, target: str) -> CurrencyRate:
        params = {"base": base, "symbols": target}
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(CURRENCY_BASE, params=params)
            resp.raise_for_status()
            data = resp.json()
        rate = data.get("rates", {}).get(target)
        if rate is None:
            raise ValueError(f"Rate not found for {target}")
        converted = amount * rate
        logger.debug("Currency converted %s %s->%s = %s", amount, base, target, converted)
        return CurrencyRate(base=base, target=target, rate=rate, converted_amount=converted)
