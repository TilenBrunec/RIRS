import os
from dataclasses import dataclass

DEFAULT_API_URL = "http://localhost:8989"


@dataclass(frozen=True)
class Settings:
    api_url: str
    email: str | None
    password: str | None
    timeout_s: float = 30.0
    analysis_wait_s: float = 45.0


def load_settings(env: dict[str, str] | None = None) -> Settings:
    source = os.environ if env is None else env
    return Settings(
        api_url=(source.get("RIFT_API_URL") or DEFAULT_API_URL).rstrip("/"),
        email=source.get("RIFT_AGENT_EMAIL") or None,
        password=source.get("RIFT_AGENT_PASSWORD") or None,
    )
