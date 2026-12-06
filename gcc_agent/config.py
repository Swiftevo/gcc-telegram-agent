"""Environment-backed configuration. Secrets are never given defaults."""

from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


def _int(name: str, default: int = 0) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_staff_ids(value: str) -> frozenset[int]:
    """Require explicit positive numeric Telegram IDs; never accept usernames."""
    if not value.strip():
        return frozenset()
    entries = [entry.strip() for entry in value.split(",")]
    if any(not entry.isascii() or not entry.isdecimal() or int(entry) <= 0
           for entry in entries):
        raise ValueError("GCC_STAFF_USER_IDS must be comma-separated positive Telegram user IDs")
    return frozenset(int(entry) for entry in entries)


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "")
    db_path: str = os.getenv("DB_PATH", "gcc_agent.db")
    admin_user_id: int = _int("ADMIN_USER_ID")
    gcc_group_id: int = _int("GCC_GROUP_ID")
    staff_group_id: int = _int("GCC_STAFF_GROUP_ID")
    staff_user_ids: frozenset[int] = _parse_staff_ids(os.getenv("GCC_STAFF_USER_IDS", ""))
    group_qa_enabled: bool = _bool("GROUP_QA_ENABLED")
    gcc_group_invite: str = os.getenv("GCC_GROUP_INVITE", "")
    webhook_url: str = os.getenv("WEBHOOK_URL", "")
    webhook_listen: str = os.getenv("WEBHOOK_LISTEN", "0.0.0.0")
    webhook_secret_token: str = os.getenv("WEBHOOK_SECRET_TOKEN", "")
    port: int = _int("PORT", 8080)
    webhook_internal_port: int = _int("WEBHOOK_INTERNAL_PORT", 8081)
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    ai_model: str = os.getenv("AI_MODEL", "gpt-4o-mini")
    ai_max_tokens: int = _int("AI_MAX_TOKENS", 800)
    retention_cleanup_mode: str = os.getenv("RETENTION_CLEANUP_MODE", "off").strip().lower()
    smtp_host: str = os.getenv("SMTP_HOST", "")
    smtp_port: int = _int("SMTP_PORT", 587)
    smtp_username: str = os.getenv("SMTP_USERNAME", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    smtp_from: str = os.getenv("SMTP_FROM", "")
    smtp_use_tls: bool = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
    email_verification_secret: str = os.getenv("EMAIL_VERIFICATION_SECRET", "")


settings = Settings()
