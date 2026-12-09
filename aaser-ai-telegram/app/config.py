from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    bot_token: str
    openrouter_api_key: str
    base_url: str
    default_model: str
    free_models: tuple[str, ...]
    db_path: str
    max_message_chars: int
    max_history_messages: int
    requests_per_minute: int
    bot_name: str

def load_settings() -> Settings:
    models = tuple(x.strip() for x in os.getenv("FREE_MODELS", "openrouter/free").split(",") if x.strip())
    default = os.getenv("DEFAULT_MODEL", "openrouter/free").strip()
    if not models or default not in models:
        raise RuntimeError("DEFAULT_MODEL must be included in FREE_MODELS.")
    invalid = [m for m in models if m != "openrouter/free" and not m.endswith(":free")]
    if invalid:
        raise RuntimeError(f"Refusing model IDs not explicitly marked free: {invalid}")
    return Settings(
        os.getenv("BOT_TOKEN", "").strip(),
        os.getenv("OPENROUTER_API_KEY", "").strip(),
        os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/"),
        default, models, os.getenv("DB_PATH", "data/aaser_ai.sqlite3"),
        int(os.getenv("MAX_MESSAGE_CHARS", "12000")),
        int(os.getenv("MAX_HISTORY_MESSAGES", "12")),
        int(os.getenv("USER_REQUESTS_PER_MINUTE", "6")),
        os.getenv("BOT_NAME", "AASER AI"),
    )

def validate_runtime(s: Settings) -> None:
    missing = [name for name, value in (("BOT_TOKEN", s.bot_token), ("OPENROUTER_API_KEY", s.openrouter_api_key)) if not value]
    if missing:
        raise RuntimeError("Missing environment variables: " + ", ".join(missing))
