"""Welcome shortcuts to the official application and GCC workspaces."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from gcc_agent.config import settings
from gcc_agent.applications.handoff import SPECIAL_APPLICATION_URL, make_apply_markup


WORKSPACE_LINKS = (
    ("GCC文件系统", "https://docs.gccofficial.org/workspace/6a9df8b8-d4ad-43d0-9e8f-ebfb838c22d5/all"),
    ("填写贡献用trace", "https://trace.gccofficial.org/login"),
    ("GCC内部协作门户", "https://portal.gccofficial.org/"),
)


def make_welcome_markup(lang: str, *, user_id: int | None = None) -> InlineKeyboardMarkup:
    """Public application entry plus workspace shortcuts for allowlisted staff."""
    application = make_apply_markup(lang, url=SPECIAL_APPLICATION_URL)
    staff_links = WORKSPACE_LINKS if type(user_id) is int and user_id in settings.staff_user_ids else ()
    return InlineKeyboardMarkup([
        *application.inline_keyboard,
        *[[InlineKeyboardButton(label, url=url)] for label, url in staff_links],
    ])
