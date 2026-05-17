import logging
import sys
from logging.handlers import RotatingFileHandler
from app.config.settings import settings

logger = logging.getLogger("travel_planner")
logger.setLevel(logging.DEBUG if settings.environment != "production" else logging.INFO)

# Console handler
ch = logging.StreamHandler(sys.stdout)
ch.setLevel(logging.DEBUG)
ch.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
logger.addHandler(ch)

# File handler
fh = RotatingFileHandler("app/logs/travel_planner.log", maxBytes=10 * 1024 * 1024, backupCount=3)
fh.setLevel(logging.INFO)
fh.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
logger.addHandler(fh)

if settings.environment != "production":
    debug_fh = RotatingFileHandler("app/logs/debug.log", maxBytes=5 * 1024 * 1024, backupCount=2)
    debug_fh.setLevel(logging.DEBUG)
    debug_fh.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
    logger.addHandler(debug_fh)
