"""Small state-based Telegram message router."""

from dataclasses import dataclass

from telegram import Update
from telegram.ext import ContextTypes

from gcc_agent.common.persistence.conversations import get_or_create_session, has_legacy_application_data

ADMIN_COMMANDS = frozenset({"/status", "/update_values"})


@dataclass(frozen=True)
class RouteResult:
    mode: str


async def route(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    guard,
) -> RouteResult:
    del context
    user_id = guard.user.user_id if guard.user else 0

    session, _ = await get_or_create_session(user_id)
    if has_legacy_application_data(session):
        return RouteResult("legacy_application")
    return RouteResult("general")
