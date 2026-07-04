"""
Centralized application configuration.

Every environment variable the app needs is declared here ONCE, as a typed
field on the Settings class. Nothing else in the codebase should call
os.getenv() directly -- import `settings` from this module instead. That
keeps configuration in one place and gives you autocomplete + type checking
everywhere it's used.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- MySQL database ----------------------------------------------------
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "library_user"
    MYSQL_PASSWORD: str = "library_pass"
    MYSQL_DATABASE: str = "ai_library_db"

    # --- JWT auth ------------------------------------------------------------
    SECRET_KEY: str = "change-this-to-a-long-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    RESET_TOKEN_EXPIRE_MINUTES: int = 30

    # --- AI service (used starting Phase 3) -----------------------------------
    AI_PROVIDER: str = "groq"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROK_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # --- App -------------------------------------------------------------------
    ENVIRONMENT: str = "development"
    FRONTEND_URL: str = "http://localhost:5173"
    MAX_BORROW_LIMIT: int = 5
    BORROW_PERIOD_DAYS: int = 14
    FINE_PER_DAY: float = 0.50

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def DATABASE_URL(self) -> str:
        """
        Builds the SQLAlchemy connection string for MySQL via the PyMySQL driver.
        charset=utf8mb4 is important: it's the only MySQL charset that can store
        the full Unicode range (emoji, non-Latin scripts in book titles, etc).
        """
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
            f"?charset=utf8mb4"
        )


@lru_cache
def get_settings() -> Settings:
    """
    Cached so the .env file is only parsed once per process instead of on
    every import. FastAPI's dependency-injection system also uses this
    pattern to make settings easy to override in tests.
    """
    return Settings()


settings = get_settings()
