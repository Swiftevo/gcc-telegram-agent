"""Separate Bot administration commands from identity operator authority."""

from gcc_agent.config import settings


def may_use_admin_commands(user_id: int) -> bool:
    """Allow the legacy operator plus optional status/reload administrators."""
    return user_id > 0 and (
        user_id == settings.admin_user_id
        or user_id in settings.admin_command_user_ids
    )
