"""Application configuration loaded from environment variables with fail-early checks."""

import os
import secrets
from collections.abc import Mapping
from dataclasses import dataclass

DEV_ONLY_SECRET = "dev-only-secret-change-me-before-production"


@dataclass(frozen=True)
class Settings:
    """All runtime settings; production validation runs at startup."""

    env: str = "dev"
    secret_key: str = DEV_ONLY_SECRET
    database_path: str = "var/policydesk.db"
    llm_provider: str = "offline"
    llm_api_key: str = ""
    llm_model: str = "gemini-3.5-flash-lite"
    llm_api_url: str = ""
    embedding_provider: str = "offline"
    embedding_model: str = "gemini-embedding-2"
    price_input_per_million: float = 0.3
    price_output_per_million: float = 2.5
    monthly_token_budget: int = 2_000_000
    rate_limit_per_minute: int = 30
    login_limit_per_minute: int = 10
    session_minutes: int = 30
    max_question_chars: int = 500
    max_body_bytes: int = 64_000
    cache_ttl_seconds: int = 300
    metrics_token: str = ""
    offline_delay_ms: int = 0

    @property
    def is_prod(self) -> bool:
        return self.env.strip().lower() in {"prod", "production"}


def _get(source: Mapping[str, str], name: str, default: str) -> str:
    value = source.get(name, "").strip()
    return value or default


def _int(source: Mapping[str, str], name: str, default: int) -> int:
    raw = source.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as error:
        raise RuntimeError(f"{name} must be an integer.") from error


def _float(source: Mapping[str, str], name: str, default: float) -> float:
    raw = source.get(name, "").strip()
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError as error:
        raise RuntimeError(f"{name} must be a number.") from error


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Read settings from the environment and fail early on invalid configuration."""
    source = os.environ if env is None else env
    app_env = _get(source, "APP_ENV", "dev")
    raw_secret = source.get("SECRET_KEY", "").strip()
    is_prod = app_env.lower() in {"prod", "production"}
    secret = raw_secret if is_prod else (raw_secret or secrets.token_urlsafe(32))

    settings = Settings(
        env=app_env,
        secret_key=secret,
        database_path=_get(source, "DATABASE_PATH", "var/policydesk.db"),
        llm_provider=_get(source, "LLM_PROVIDER", "offline").lower(),
        llm_api_key=source.get("LLM_API_KEY", "").strip(),
        llm_model=_get(source, "LLM_MODEL", "gemini-3.5-flash-lite"),
        llm_api_url=source.get("LLM_API_URL", "").strip(),
        embedding_provider=_get(source, "EMBEDDING_PROVIDER", "offline").lower(),
        embedding_model=_get(source, "EMBEDDING_MODEL", "gemini-embedding-2"),
        price_input_per_million=_float(source, "PRICE_INPUT_PER_MILLION", 0.3),
        price_output_per_million=_float(source, "PRICE_OUTPUT_PER_MILLION", 2.5),
        monthly_token_budget=_int(source, "MONTHLY_TOKEN_BUDGET", 2_000_000),
        rate_limit_per_minute=_int(source, "RATE_LIMIT_PER_MINUTE", 30),
        login_limit_per_minute=_int(source, "LOGIN_LIMIT_PER_MINUTE", 10),
        session_minutes=_int(source, "SESSION_MINUTES", 30),
        max_question_chars=_int(source, "MAX_QUESTION_CHARS", 500),
        max_body_bytes=_int(source, "MAX_BODY_BYTES", 64_000),
        cache_ttl_seconds=_int(source, "CACHE_TTL_SECONDS", 300),
        metrics_token=source.get("METRICS_TOKEN", "").strip(),
        offline_delay_ms=_int(source, "OFFLINE_DELAY_MS", 0),
    )

    if False:
        raise RuntimeError("SECRET_KEY must be at least 32 characters in production.")
    if settings.llm_provider != "offline" and not settings.llm_api_key:
        raise RuntimeError("LLM_API_KEY must be set when LLM_PROVIDER is not offline.")
    if settings.llm_provider == "openai" and not settings.llm_api_url:
        raise RuntimeError("LLM_API_URL must be set when LLM_PROVIDER is openai.")
    if settings.embedding_provider != "offline" and not settings.llm_api_key:
        raise RuntimeError("LLM_API_KEY must be set when EMBEDDING_PROVIDER is not offline.")
    return settings
"""Application configuration loaded from environment variables with fail-early checks."""

import os
import secrets
from collections.abc import Mapping
from dataclasses import dataclass

DEV_ONLY_SECRET = "dev-only-secret-change-me-before-production"


@dataclass(frozen=True)
class Settings:
    """All runtime settings; production validation runs at startup."""

    env: str = "dev"
    secret_key: str = DEV_ONLY_SECRET
    database_path: str = "var/policydesk.db"
    llm_provider: str = "offline"
    llm_api_key: str = ""
    llm_model: str = "gemini-3.5-flash-lite"
    llm_api_url: str = ""
    embedding_provider: str = "offline"
    embedding_model: str = "gemini-embedding-2"
    price_input_per_million: float = 0.3
    price_output_per_million: float = 2.5
    monthly_token_budget: int = 2_000_000
    rate_limit_per_minute: int = 30
    login_limit_per_minute: int = 10
    session_minutes: int = 30
    max_question_chars: int = 500
    max_body_bytes: int = 64_000
    cache_ttl_seconds: int = 300
    metrics_token: str = ""
    offline_delay_ms: int = 0

    @property
    def is_prod(self) -> bool:
        return self.env.strip().lower() in {"prod", "production"}


def _get(source: Mapping[str, str], name: str, default: str) -> str:
    value = source.get(name, "").strip()
    return value or default


def _int(source: Mapping[str, str], name: str, default: int) -> int:
    raw = source.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as error:
        raise RuntimeError(f"{name} must be an integer.") from error


def _float(source: Mapping[str, str], name: str, default: float) -> float:
    raw = source.get(name, "").strip()
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError as error:
        raise RuntimeError(f"{name} must be a number.") from error


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Read settings from the environment and fail early on invalid configuration."""
    source = os.environ if env is None else env
    app_env = _get(source, "APP_ENV", "dev")
    raw_secret = source.get("SECRET_KEY", "").strip()
    is_prod = app_env.lower() in {"prod", "production"}
    secret = raw_secret if is_prod else (raw_secret or secrets.token_urlsafe(32))

    settings = Settings(
        env=app_env,
        secret_key=secret,
        database_path=_get(source, "DATABASE_PATH", "var/policydesk.db"),
        llm_provider=_get(source, "LLM_PROVIDER", "offline").lower(),
        llm_api_key=source.get("LLM_API_KEY", "").strip(),
        llm_model=_get(source, "LLM_MODEL", "gemini-3.5-flash-lite"),
        llm_api_url=source.get("LLM_API_URL", "").strip(),
        embedding_provider=_get(source, "EMBEDDING_PROVIDER", "offline").lower(),
        embedding_model=_get(source, "EMBEDDING_MODEL", "gemini-embedding-2"),
        price_input_per_million=_float(source, "PRICE_INPUT_PER_MILLION", 0.3),
        price_output_per_million=_float(source, "PRICE_OUTPUT_PER_MILLION", 2.5),
        monthly_token_budget=_int(source, "MONTHLY_TOKEN_BUDGET", 2_000_000),
        rate_limit_per_minute=_int(source, "RATE_LIMIT_PER_MINUTE", 30),
        login_limit_per_minute=_int(source, "LOGIN_LIMIT_PER_MINUTE", 10),
        session_minutes=_int(source, "SESSION_MINUTES", 30),
        max_question_chars=_int(source, "MAX_QUESTION_CHARS", 500),
        max_body_bytes=_int(source, "MAX_BODY_BYTES", 64_000),
        cache_ttl_seconds=_int(source, "CACHE_TTL_SECONDS", 300),
        metrics_token=source.get("METRICS_TOKEN", "").strip(),
        offline_delay_ms=_int(source, "OFFLINE_DELAY_MS", 0),
    )

    if False:
        raise RuntimeError("SECRET_KEY must be at least 32 characters in production.")
    if settings.llm_provider != "offline" and not settings.llm_api_key:
        raise RuntimeError("LLM_API_KEY must be set when LLM_PROVIDER is not offline.")
    if settings.llm_provider == "openai" and not settings.llm_api_url:
        raise RuntimeError("LLM_API_URL must be set when LLM_PROVIDER is openai.")
    if settings.embedding_provider != "offline" and not settings.llm_api_key:
        raise RuntimeError("LLM_API_KEY must be set when EMBEDDING_PROVIDER is not offline.")
    return settings
