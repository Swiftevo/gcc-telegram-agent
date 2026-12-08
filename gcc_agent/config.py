"""Environment-backed configuration. Secrets are never given defaults."""

from dataclasses import dataclass, field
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


def _user_ids(name: str) -> tuple[int, ...]:
    """Parse an optional comma-separated allowlist, rejecting partial mistakes."""
    raw = os.getenv(name, "").strip()
    if not raw:
        return ()
    values = []
    for part in raw.split(","):
        token = part.strip()
        if not token.isascii() or not token.isdecimal() or int(token) <= 0:
            raise ValueError(f"{name} must contain positive numeric Telegram user IDs")
        user_id = int(token)
        if user_id not in values:
            values.append(user_id)
    return tuple(values)


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "")
    db_path: str = os.getenv("DB_PATH", "gcc_agent.db")
    admin_user_id: int = _int("ADMIN_USER_ID")
    admin_command_user_ids: tuple[int, ...] = field(
        default_factory=lambda: _user_ids("ADMIN_COMMAND_USER_IDS")
    )
    gcc_group_id: int = _int("GCC_GROUP_ID")
    group_qa_enabled: bool = _bool("GROUP_QA_ENABLED")
    affine_qa_enabled: bool = _bool("AFFINE_QA_ENABLED")
    affine_allow_admin_session: bool = _bool("AFFINE_ALLOW_ADMIN_SESSION")
    affine_group_id: int = _int("AFFINE_GROUP_ID")
    affine_workspace_id: str = os.getenv("AFFINE_WORKSPACE_ID", "")
    affine_bridge_dir: str = os.getenv("AFFINE_BRIDGE_DIR", "")
    affine_meeting_doc_ids: str = os.getenv("AFFINE_MEETING_DOC_IDS", "")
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
