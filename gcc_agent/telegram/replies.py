"""Bounded Q&A delivery with a plain-text fallback for rejected formatting."""

import logging
import re

from telegram import Message
from telegram.error import BadRequest

logger = logging.getLogger(__name__)
TEXT_LIMIT = 4000


def split_reply(text: str) -> list[str]:
    """Prefer line/word boundaries and keep fitting source URLs in one chunk.

    Budget UTF-16 units without cutting a Unicode code point. An unbroken
    token longer than TEXT_LIMIT must still be hard-split to fit Telegram.
    """
    parts = []
    urls = list(re.finditer(r"https?://[^\s<>]+", text, re.IGNORECASE))
    start = 0
    while start < len(text):
        end = start
        units = 0
        while end < len(text):
            width = 2 if ord(text[end]) > 0xFFFF else 1
            if units + width > TEXT_LIMIT:
                break
            units += width
            end += 1
        if end < len(text):
            # Also protect URLs adjacent to Chinese prose without whitespace.
            for url in urls:
                if start < url.start() < end < url.end():
                    end = url.start()
                    break
            line_end = text.rfind("\n", start, end) + 1
            if line_end > start and text[start:line_end].strip():
                end = line_end
            else:
                breaks = list(re.finditer(r"\s+", text[start:end]))
                if breaks:
                    word_end = start + breaks[-1].end()
                    if text[start:word_end].strip():
                        end = word_end
        parts.append(text[start:end])
        start = end
    return parts or [text]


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
