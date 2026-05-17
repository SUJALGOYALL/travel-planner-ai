from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

# pydantic v2 moved BaseSettings to `pydantic-settings` package.
# Try to use pydantic-settings (recommended), fall back to pydantic v1 BaseSettings,
# and as a last resort use a lightweight env-backed object to avoid import-time failures.
try:
    from pydantic import Field
    from pydantic_settings import BaseSettings, SettingsConfigDict

    class Settings(BaseSettings):
        app_name: str = "Travel Planner AI"
        environment: str = Field("production", env="ENVIRONMENT")
        openweather_api_key: str = Field("", env="OPENWEATHER_API_KEY")
        database_url: str = Field("sqlite+aiosqlite:///" + str(BASE_DIR / "data" / "travel_planner.db"), env="DATABASE_URL")
        default_currency: str = Field("INR", env="DEFAULT_CURRENCY")
        default_locale: str = Field("en_IN", env="DEFAULT_LOCALE")
        max_budget_multiplier: float = Field(0.25, env="MAX_BUDGET_MULTIPLIER")

        model_config = SettingsConfigDict(env_file=str(BASE_DIR / ".." / ".env"), env_file_encoding="utf-8")

    settings = Settings()
except Exception:
    try:
        from pydantic import BaseSettings, Field

        class Settings(BaseSettings):
            app_name: str = "Travel Planner AI"
            environment: str = Field("production", env="ENVIRONMENT")
            openweather_api_key: str = Field("", env="OPENWEATHER_API_KEY")
            database_url: str = Field("sqlite+aiosqlite:///" + str(BASE_DIR / "data" / "travel_planner.db"), env="DATABASE_URL")
            default_currency: str = Field("INR", env="DEFAULT_CURRENCY")
            default_locale: str = Field("en_IN", env="DEFAULT_LOCALE")
            max_budget_multiplier: float = Field(0.25, env="MAX_BUDGET_MULTIPLIER")

            class Config:
                env_file = BASE_DIR / ".." / ".env"
                env_file_encoding = "utf-8"

        settings = Settings()
    except Exception:
        class Settings:
            app_name: str = os.getenv("APP_NAME", "Travel Planner AI")
            environment: str = os.getenv("ENVIRONMENT", "production")
            openweather_api_key: str = os.getenv("OPENWEATHER_API_KEY", "")
            database_url: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///" + str(BASE_DIR / "data" / "travel_planner.db"))
            default_currency: str = os.getenv("DEFAULT_CURRENCY", "INR")
            default_locale: str = os.getenv("DEFAULT_LOCALE", "en_IN")
            max_budget_multiplier: float = float(os.getenv("MAX_BUDGET_MULTIPLIER", "0.25"))

        settings = Settings()
