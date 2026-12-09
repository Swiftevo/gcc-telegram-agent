"""Default-deny request guard for Telegram messages."""

from dataclasses import dataclass
import logging

from telegram import Update
from telegram.ext import ContextTypes

from gcc_agent.access.handler import send_limited_welcome
from gcc_agent.admin.permissions import may_use_admin_commands
from gcc_agent.access.models import ACTOR_HUMAN
from gcc_agent.access.rules import qa_decision
from gcc_agent.common.persistence import users
from gcc_agent.config import settings
from gcc_agent.qa.messages import COMMUNITY_INVITE_FOOTER

logger = logging.getLogger(__name__)
DAILY_LIMIT = 20
PRIVATE_GROUP_QA_REASON = "private_group_qa"


def detect_language(update: Update) -> str:
    code = ""
    if update.effective_user and update.effective_user.language_code:
        code = update.effective_user.language_code.lower()
    if code in ("zh-tw", "zh-hk", "zh-mo"):
        return "zh-TW"
    if code in ("zh-cn", "zh-sg", "zh"):
        return "zh-CN"
    if code.startswith("en"):
        return "en"
    return "zh-TW"


def message(lang: str, key: str) -> str:
    messages = {
        "blocked": {
            "zh-TW": "你目前無法使用此服務。如有疑問請聯絡 GCC。",
            "zh-CN": "你目前无法使用此服务。如有疑问请联系 GCC。",
            "en": "You are currently unable to use this service. Contact GCC if you have questions.",
        },
        "rate_limited": {
            "zh-TW": f"⏳ 你今天已經達到 {DAILY_LIMIT} 條對話上限。\n\n明天再來繼續交流！{COMMUNITY_INVITE_FOOTER['zh-TW']}",
            "zh-CN": f"⏳ 你今天已达到 {DAILY_LIMIT} 条对话上限。\n\n明天再来继续交流！{COMMUNITY_INVITE_FOOTER['zh-CN']}",
            "en": f"⏳ You've reached today's limit of {DAILY_LIMIT} messages.\n\nCome back tomorrow!{COMMUNITY_INVITE_FOOTER['en']}",
        },
        "not_member": {
            "zh-TW": "👋 你好！\n\n你目前沒有 GCC 成員權限。\n\n🌐 https://www.gccofficial.org",
            "zh-CN": "👋 你好！\n\n你目前没有 GCC 成员权限。\n\n🌐 https://www.gccofficial.org",
            "en": "👋 Hello!\n\nYou do not currently have GCC member access.\n\n🌐 https://www.gccofficial.org",
        },
        "admin_denied": {
            "zh-TW": "此指令只供指定管理員使用。",
            "zh-CN": "此指令仅供指定管理员使用。",
            "en": "Only a designated GCC administrator may use this command.",
        },
    }
    values = messages.get(key, messages["not_member"])
    return values.get(lang, values["zh-TW"])


async def verify_group_membership(
    user_id: int,
    lang: str,
    context: ContextTypes.DEFAULT_TYPE,
) -> bool:
    """Check the configured group live and persist only its current access state."""
    del lang
    if not settings.gcc_group_id:
        logger.warning("group membership check denied: GCC_GROUP_ID missing")
        return False
    try:
        member = await context.bot.get_chat_member(settings.gcc_group_id, user_id)
        allowed = member.status in ("member", "administrator", "creator")
        await users.update_user_group_membership(user_id, allowed)
        return allowed
    except Exception:
        logger.exception("group membership check failed user_id=%s", user_id)
        return False


@dataclass
class GuardResult:
    passed: bool
    user: object | None = None
    lang: str = "zh-TW"
    reason: str = ""


async def _load_user(update: Update):
    tg_user = update.effective_user
    if tg_user is None or update.message is None:
        return None, "zh-TW"

    lang = detect_language(update)
    user, created = await users.get_or_create_user(
        tg_user.id,
        tg_user.username or "",
        tg_user.first_name or "",
        lang,
    )
    if not created and user.detected_lang != lang:
        await users.update_user_lang(user.user_id, lang)
        user.detected_lang = lang
    return user, getattr(user, "preferred_lang", "") or lang


async def run_admin_guard(update: Update) -> GuardResult:
    """Authorize private admin commands without membership or Q&A quota."""
    tg_user = update.effective_user
    if (update.message is None or tg_user is None
            or getattr(tg_user, "is_bot", False)
            or update.effective_chat is None
            or update.effective_chat.type != "private"):
        return GuardResult(False, reason="no_private_user")

    if not may_use_admin_commands(tg_user.id):
        logger.info("admin command denied user_id=%s", tg_user.id)
        await update.message.reply_text(message(detect_language(update), "admin_denied"))
        return GuardResult(False, reason="admin_denied")

    user, lang = await _load_user(update)
    if user is None:
        return GuardResult(False, reason="no_user")
    if user.is_blocked:
        await update.message.reply_text(message(lang, "blocked"))
        return GuardResult(False, user, lang, "blocked")
    return GuardResult(True, user, lang, "admin")


async def run_guard(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> GuardResult:
    user, lang = await _load_user(update)
    if user is None:
        return GuardResult(False, reason="no_user")

    access = qa_decision(user)
    if access.reason == "blocked":
        await update.message.reply_text(message(lang, "blocked"))
        return GuardResult(False, user, lang, "blocked")
    private_group_qa = False
    if user.actor_type == ACTOR_HUMAN:
        private_group_qa = await verify_group_membership(user.user_id, lang, context)
        allowed = private_group_qa
    else:
        allowed = access.allowed

    if not allowed:
        await send_limited_welcome(update, user, lang)
        logger.info(
            "welcome-only user_id=%s actor_type=%s access_level=%s",
            user.user_id,
            user.actor_type,
            user.access_level,
        )
        return GuardResult(False, user, lang, "welcome_only")

    if not await users.try_increment_daily_count(user.user_id, DAILY_LIMIT):
        await update.message.reply_text(message(lang, "rate_limited"))
        return GuardResult(False, user, lang, "rate_limited")
    reason = PRIVATE_GROUP_QA_REASON if private_group_qa else ""
    return GuardResult(True, user, lang, reason)


async def run_group_qa_guard(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    *,
    consume_quota: bool = True,
) -> GuardResult:
    """Allow scoped group Q&A; a mention-only prompt does not consume quota."""
    del context
    tg_user = update.effective_user
    if tg_user is None or update.message is None:
        return GuardResult(False, reason="no_user")
    if getattr(tg_user, "is_bot", False) is True:
        return GuardResult(False, reason="bot_sender")

    user, lang = await _load_user(update)
    if user is None:
        return GuardResult(False, reason="no_user")
    if user.is_blocked:
        logger.info("blocked group Q&A user_id=%s", user.user_id)
        return GuardResult(False, user, lang, "blocked")
    if consume_quota and not await users.try_increment_daily_count(user.user_id, DAILY_LIMIT):
        await update.message.reply_text(message(lang, "rate_limited"))
        return GuardResult(False, user, lang, "rate_limited")
    return GuardResult(True, user, lang, "group_qa")
