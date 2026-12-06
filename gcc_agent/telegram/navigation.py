"""Welcome shortcuts to the official application and GCC workspaces."""

import asyncio
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from gcc_agent.config import settings
from gcc_agent.applications.handoff import SPECIAL_APPLICATION_URL, make_apply_markup


logger = logging.getLogger(__name__)

WORKSPACE_LINKS = (
    ("GCC文件系统", "https://docs.gccofficial.org/workspace/6a9df8b8-d4ad-43d0-9e8f-ebfb838c22d5/all"),
    ("填写贡献用trace", "https://trace.gccofficial.org/login"),
    ("GCC内部协作门户", "https://portal.gccofficial.org/"),
)


def make_welcome_markup(lang: str, *, user_id: int | None = None, staff_member: bool = False) -> InlineKeyboardMarkup:
    """Public application entry plus workspace shortcuts for verified staff."""
    application = make_apply_markup(lang, url=SPECIAL_APPLICATION_URL)
    staff_links = WORKSPACE_LINKS if type(user_id) is int and user_id > 0 and (staff_member or user_id in settings.staff_user_ids) else ()
    return InlineKeyboardMarkup([
        *application.inline_keyboard,
        *[[InlineKeyboardButton(label, url=url)] for label, url in staff_links],
    ])


async def make_verified_welcome_markup(
    lang: str, *, user_id: int | None = None, bot=None
) -> InlineKeyboardMarkup:
    """Check only the dedicated staff group, without persisting or caching membership."""
    staff = False
    group_id = getattr(settings, "staff_group_id", 0)
    if (type(user_id) is int and user_id > 0
            and user_id not in settings.staff_user_ids and group_id < 0 and bot is not None):
        try:
            async with asyncio.timeout(5):
                member = await bot.get_chat_member(group_id, user_id)
            staff = member.status in ("member", "administrator", "creator") or (
                member.status == "restricted" and member.is_member is True
            )
        except Exception as exc:
            logger.warning("staff membership check unavailable type=%s", type(exc).__name__)
    return make_welcome_markup(lang, user_id=user_id, staff_member=staff)
