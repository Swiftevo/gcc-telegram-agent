"""Internal-group-only adapter; document answers never enter general QA history."""

import asyncio
import logging
import re
import time

from gcc_agent.access.guard import run_group_qa_guard
from gcc_agent.config import settings
from gcc_agent.qa.service import call_ai
from gcc_agent.privacy import is_privacy_request, privacy_notice
from gcc_agent.access.guard import detect_language
from gcc_agent.telegram.replies import reply_safely
from gcc_agent.affine.meetings import (
    EXIT_CUES, configuration_key, context_key, evidence_messages,
    read_meetings, redact_access_links, select_meetings, wants_meeting,
)

logger = logging.getLogger(__name__)
TTL = 1800


def notice(lang, kind):
    values = {
        "private": ("AFFiNE 會議查詢只在指定的 GCC 內部群組提供。", "AFFiNE 会议查询只在指定的 GCC 内部群组提供。", "AFFiNE meeting Q&A is available only in the designated internal GCC group."),
        "unavailable": ("目前無法讀取已授權的會議資料，請稍後再試；未使用其他來源推測。", "目前无法读取已授权的会议资料，请稍后再试；未使用其他来源推测。", "The approved meeting sources are unavailable. Please try again later."),
        "missing": ("已授權的會議清單中找不到指定日期的記錄。", "已授权的会议清单中找不到指定日期的记录。", "That date is not in the approved meeting list."),
        "empty": ("這份會議文件的各組更新表格仍未填寫；討論欄請以原文為準。", "这份会议文件的各组更新表格仍未填写；讨论栏请以原文为准。", "The group-update tables in this document are unfilled. Refer to the document for discussion fields."),
        "exit": ("已結束本次會議問答。", "已结束本次会议问答。", "Meeting Q&A ended."),
    }
    return values[kind][{"zh-TW": 0, "zh-CN": 1, "en": 2}.get(lang, 0)]


async def handle_affine_message(update, context, *, bot_username="", mentions_bot=False, text="") -> bool:
    if not getattr(settings, "affine_qa_enabled", False):
        return False
    message, chat, user = update.message, update.effective_chat, update.effective_user
    if message is None or chat is None or user is None:
        return False
    del bot_username
    query = text.strip()
    if chat.type == "private":
        if wants_meeting(query):
            await reply_safely(message, notice("zh-TW", "private"), parse_mode=None)
            return True
        return False
    if chat.type not in ("group", "supergroup") or not mentions_bot:
        return False
    # A reference to internal meetings in any other group never reaches a source
    # or the general model route, including when a user forwards a bot answer.
    if chat.id != settings.affine_group_id:
        return wants_meeting(query)
    if is_privacy_request(query):
        await reply_safely(message, privacy_notice(detect_language(update)), parse_mode=None)
        return True
    if query.startswith("/") and not query.startswith("/meeting"):
        return True
    if getattr(user, "is_bot", False) or getattr(message, "sender_chat", None) is not None:
        return True
    now = time.monotonic()
    sessions = context.bot_data.setdefault("affine_meeting_sessions", {})
    for stale in [key for key, item in sessions.items() if now - item["at"] > TTL]:
        sessions.pop(stale, None)
    key = context_key(chat.id, user.id, getattr(message, "message_thread_id", None) or 0)
    fingerprint = configuration_key(settings)
    current = sessions.get(key, {})
    active = current.get("configuration") == fingerprint and now - current.get("at", 0) <= TTL
    if query in EXIT_CUES:
        sessions.pop(key, None)
        await reply_safely(message, notice("zh-TW", "exit"), parse_mode=None)
        return True
    if not wants_meeting(query, active):
        return False
    try:
        member = await context.bot.get_chat_member(chat.id, user.id)
        if member.status not in ("member", "administrator", "creator"):
            sessions.pop(key, None)
            return True
    except Exception:
        sessions.pop(key, None)
        logger.warning("AFFiNE membership verification unavailable")
        return True
    guard = await run_group_qa_guard(update, context)
    if not guard.passed or getattr(guard.user, "actor_type", "") != "human":
        sessions.pop(key, None)
        return True
    try:
        documents = await read_meetings(settings)
        selected = select_meetings(query, documents)
        if active and not re.search(r"20\d{2}|\d{1,2}月|最新|latest|組長|组长|/meeting", query, re.I):
            previous = set(current.get("selected_ids", []))
            selected = [document for document in documents if document.doc_id in previous] or selected
    except Exception:
        # Exceptions can include bridge stderr or session material. Never log
        # their text, stdout, query or traceback.
        logger.warning("AFFiNE meeting read unavailable")
        await reply_safely(message, notice(guard.lang, "unavailable"), parse_mode=None)
        return True
    if not selected:
        await reply_safely(message, notice(guard.lang, "missing"), parse_mode=None)
        return True
    history = current.get("history", []) if active else []
    answer, _ = await call_ai(evidence_messages(query, selected, documents, guard.lang, history), guard.lang)
    answer = redact_access_links(answer)
    source_label = {"zh-TW": "來源", "zh-CN": "来源", "en": "Sources"}.get(guard.lang, "來源")
    sources = "\n".join(f"{meeting.title} ({meeting.meeting_date.isoformat()})\n{meeting.url}" for meeting in selected)
    newest = max(documents, key=lambda meeting: meeting.meeting_date)
    latest_note = ""
    if newest.meeting_date > max(meeting.meeting_date for meeting in selected) and newest.has_updates is False:
        latest_note = "\n\n" + newest.title + ": " + notice(guard.lang, "empty") + "\n" + newest.url
    final = answer + "\n\n" + source_label + ":\n" + sources + latest_note
    await reply_safely(message, final, parse_mode=None)
    if len(sessions) >= 1000 and key not in sessions:
        sessions.pop(min(sessions, key=lambda item: sessions[item]["at"]))
    sessions[key] = {
        "at": now, "configuration": fingerprint,
        "selected_ids": [meeting.doc_id for meeting in selected],
        "history": (history + [{"role": "user", "content": query}, {"role": "assistant", "content": answer}])[-8:],
    }
    def expire():
        if sessions.get(key, {}).get("at") == now:
            sessions.pop(key, None)
    asyncio.get_running_loop().call_later(TTL, expire)
    return True
