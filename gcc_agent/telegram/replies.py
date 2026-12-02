"""Bounded Q&A delivery with a plain-text fallback for rejected formatting."""

import logging

from telegram import Message
from telegram.error import BadRequest

logger = logging.getLogger(__name__)
TEXT_LIMIT = 4000


def split_reply(text: str) -> list[str]:
    """Preserve all text, budgeting UTF-16 units without splitting emoji."""
    parts = []
    start = 0
    units = 0
    for index, char in enumerate(text):
        width = 2 if ord(char) > 0xFFFF else 1
        if units + width > TEXT_LIMIT:
            parts.append(text[start:index])
            start = index
            units = 0
        units += width
    parts.append(text[start:])
    return parts


async def reply_safely(
    message: Message, text: str, *, parse_mode: str | None = None, reply_markup=None
) -> None:
    """Retry only explicit entity parse errors; never retry ambiguous delivery."""
    parts = split_reply(text)
    # Splitting Markdown can break paired delimiters and links. Long answers use
    # plain text throughout, preserving the answer and source URLs verbatim.
    mode = parse_mode if len(parts) == 1 else None
    for index, part in enumerate(parts):
        markup = reply_markup if index == len(parts) - 1 else None
        try:
            await message.reply_text(part, parse_mode=mode, reply_markup=markup)
        except BadRequest as exc:
            error = str(exc).lower()
            if mode is None or not (
                "can't parse entities" in error or "can't find end of" in error
            ):
                raise
            logger.warning("Q&A formatting rejected; retrying as plain text")
            await message.reply_text(part, parse_mode=None, reply_markup=markup)
