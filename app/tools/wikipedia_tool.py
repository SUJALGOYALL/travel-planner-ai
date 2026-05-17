import httpx
import urllib.parse
from app.config.constants import WIKIPEDIA_API
from app.models.tool_models import WikipediaSummary
from app.utils.logger import logger


class WikipediaTool:
    async def get_destination_summary(self, title: str) -> WikipediaSummary:
        if not title:
            return WikipediaSummary(title="", extract="No summary available.", url="")

        # basic sanitization
        cleaned = title.strip()
        if len(cleaned) > 60 or any(word.lower() in cleaned.lower() for word in ["and", "options", "please"]):
            logger.debug("WikipediaTool: title looks invalid, returning fallback for '%s'", title)
            return WikipediaSummary(title=cleaned, extract="No reliable wiki summary available.", url="")

        encoded = urllib.parse.quote(cleaned)
        url = f"{WIKIPEDIA_API}/{encoded}"
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                data = resp.json()
            logger.debug("Fetched wikipedia summary for %s", cleaned)
            return WikipediaSummary(title=data.get("title", cleaned), extract=data.get("extract", ""), url=data.get("content_urls", {}).get("desktop", {}).get("page", ""))
        except Exception as exc:
            logger.warning("Wikipedia API failed for '%s': %s", cleaned, exc)
            return WikipediaSummary(title=cleaned, extract="No reliable wiki summary available.", url="")
