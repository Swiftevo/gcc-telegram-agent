"""Telegram application composition root."""

import logging
import re

from telegram import Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from gcc_agent.access.messages import welcome_text
from gcc_agent.admin.handler import handle_admin
from gcc_agent.access.handler import (
    handle_block,
    handle_email_shelved,
    handle_grant,
    handle_unblock,
    handle_whoami,
)
from gcc_agent.applications.handoff import handoff_text, make_apply_markup
from gcc_agent.common.persistence import users
from gcc_agent.common.persistence.database import init_db
from gcc_agent.common.persistence.conversations import (
    archive_legacy_application_session,
    get_active_session,
    has_legacy_application_data,
)
from gcc_agent.common.persistence.users import get_user
from gcc_agent.config import settings
from gcc_agent.ops.runtime import (
    handle_application_error,
    start_operations,
    stop_operations,
)
from gcc_agent.privacy import is_privacy_request, privacy_notice
from gcc_agent.qa.handler import handle_general
from gcc_agent.affine.handler import handle_affine_message
from gcc_agent.affine.meetings import validate_configuration as validate_affine_configuration
from gcc_agent.access.guard import (
    PRIVATE_GROUP_QA_REASON,
    detect_language,
    run_admin_guard,
    run_group_qa_guard,
    run_guard,
)
from gcc_agent.telegram.router import ADMIN_COMMANDS, route
from gcc_agent.telegram.language import (
    LANGUAGE_PROMPTS,
    LANGUAGE_SAVED,
    LANGUAGE_USAGE,
    ensure_user,
    language_markup,
    normalize_language,
    stored_language,
)

logger = logging.getLogger(__name__)
WEBHOOK_SECRET_PATTERN = re.compile(r"[A-Za-z0-9_-]{32,256}")


class TokenRedactionFilter(logging.Filter):
    pattern = re.compile(r"bot\d+:[A-Za-z0-9_-]+")

    def filter(self, record: logging.LogRecord) -> bool:
        # Redact the fully rendered message. HTTP clients pass URL objects in
        # ``record.args``; filtering only string arguments leaves bot tokens in logs.
        record.msg = self.pattern.sub("bot[REDACTED]", record.getMessage())
        record.args = ()
        return True


def setup_logging() -> None:
    logging.basicConfig(
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", level=logging.INFO
    )
    for handler in logging.root.handlers:
        handler.addFilter(TokenRedactionFilter())


def validate_webhook_configuration(webhook_url: str, secret_token: str) -> None:
    """Require a strong Telegram-compatible secret whenever webhook mode is enabled."""
    if not webhook_url:
        return
    if not WEBHOOK_SECRET_PATTERN.fullmatch(secret_token or ""):
        raise ValueError(
            "WEBHOOK_SECRET_TOKEN must contain 32-256 characters using only "
            "letters, numbers, underscores, or hyphens when WEBHOOK_URL is configured"
        )


def message_mentions_bot(text: str, bot_username: str) -> bool:
    if not text or not bot_username:
        return False
    mention = rf"(?<!\w)@{re.escape(bot_username.lstrip('@'))}(?!\w)"
    return re.search(mention, text, flags=re.IGNORECASE) is not None


def remove_bot_mentions(text: str, bot_username: str) -> str:
    if not text or not bot_username:
        return (text or "").strip()
    mention = rf"(?<!\w)@{re.escape(bot_username.lstrip('@'))}(?!\w)"
    return re.sub(mention, "", text, flags=re.IGNORECASE).strip()


def group_question_required(lang: str) -> str:
    return {
        "zh-TW": "請在 mention 後加上你的問題。",
        "zh-CN": "请在 mention 后加上你的问题。",
        "en": "Please add your question after the mention.",
    }.get(lang, "請在 mention 後加上你的問題。")


async def get_bot_username(context) -> str:
    cached = context.bot_data.get("bot_username") if hasattr(context, "bot_data") else None
    if cached:
        return cached

    bot_user = await context.bot.get_me()
    username = getattr(bot_user, "username", "") or ""
    if hasattr(context, "bot_data"):
        context.bot_data["bot_username"] = username
    return username


async def should_handle_group_message(update: Update, context) -> bool:
    if update.message is None or update.effective_chat is None:
        return False
    if not settings.group_qa_enabled:
        logger.info("group message ignored because GROUP_QA_ENABLED is false")
        return False
    if not settings.gcc_group_id:
        logger.info("group message ignored because GCC_GROUP_ID is not configured")
        return False
    if update.effective_chat.id != settings.gcc_group_id:
        logger.info("group message ignored chat_id=%s", update.effective_chat.id)
        return False

    bot_username = await get_bot_username(context)
    return message_mentions_bot(update.message.text or "", bot_username)


async def handle_message(update: Update, context) -> None:
    if update.message is None:
        return
    if await handle_affine_message(update, context, text=update.message.text or ""):
        return
    guard = await run_guard(update, context)
    if not guard.passed:
        return
    result = await route(update, context, guard)
    if result.mode == "legacy_application":
        session = await get_active_session(guard.user.user_id)
        if session is not None and has_legacy_application_data(session):
            await archive_legacy_application_session(session.session_id)
        await update.message.reply_text(
            handoff_text(guard.lang, legacy=True),
            reply_markup=make_apply_markup(guard.lang),
        )
    elif guard.reason == PRIVATE_GROUP_QA_REASON:
        await handle_general(update, context, guard, allow_application=False)
    else:
        await handle_general(update, context, guard)


async def handle_admin_command(update: Update, context) -> None:
    if update.message is None:
        return
    tokens = (update.message.text or "").split(maxsplit=1)
    if not tokens:
        return
    command = tokens[0].split("@", 1)[0].lower()
    if command not in ADMIN_COMMANDS:
        return
    guard = await run_admin_guard(update)
    if guard.passed:
        await handle_admin(update, context, guard, command)


async def handle_group_message(update: Update, context) -> None:
    if getattr(settings, "affine_qa_enabled", False) and update.message is not None:
        bot_username = await get_bot_username(context)
        raw_text = update.message.text or ""
        if await handle_affine_message(
            update, context, bot_username=bot_username,
            mentions_bot=message_mentions_bot(raw_text, bot_username),
            text=remove_bot_mentions(raw_text, bot_username),
        ):
            return
    if not await should_handle_group_message(update, context):
        return

    bot_username = await get_bot_username(context)
    user_text = remove_bot_mentions(update.message.text or "", bot_username)
    if is_privacy_request(user_text):
        await update.message.reply_text(privacy_notice(detect_language(update)))
        return

    if user_text.startswith("/"):
        logger.info("group command ignored")
        return
    if not user_text:
        guard = await run_group_qa_guard(update, context, consume_quota=False)
        if not guard.passed:
            return
        await update.message.reply_text(group_question_required(guard.lang))
        return

    guard = await run_group_qa_guard(update, context)
    if not guard.passed:
        return

    raw_thread_id = getattr(update.message, "message_thread_id", 0)
    thread_id = raw_thread_id if isinstance(raw_thread_id, int) else 0
    await handle_general(
        update,
        context,
        guard,
        user_text_override=user_text,
        scope_type="group",
        scope_id=update.effective_chat.id,
        thread_id=thread_id,
        allow_application=False,
    )


async def handle_callback(update: Update, context) -> None:
    query = update.callback_query
    if query is None:
        return
    await query.answer()
    if update.effective_chat is None or update.effective_chat.type != "private":
        logger.info("non-private callback ignored")
        return
    query_data = getattr(query, "data", "") or ""
    if query_data.startswith("language:"):
        lang = normalize_language(query_data.partition(":")[2])
        detected_lang = detect_language(update)
        user = await ensure_user(update, detected_lang)
        if user is None or lang is None:
            return
        await users.update_user_preferred_lang(user.user_id, lang)
        await query.message.reply_text(LANGUAGE_SAVED[lang])
        return
    user = await get_user(query.from_user.id)
    if query_data in ("intent_apply", "intent_exit"):
        # Legacy buttons may remain in Telegram after access eligibility changes.
        # This public handoff does not grant Q&A or create a user/session.
        lang = getattr(user, "preferred_lang", "") or detect_language(update)
        session = await get_active_session(query.from_user.id) if user else None
        legacy = session is not None and has_legacy_application_data(session)
        if legacy:
            await archive_legacy_application_session(session.session_id)
        await query.message.reply_text(
            handoff_text(lang, legacy=legacy),
            reply_markup=make_apply_markup(lang),
        )


async def handle_start(update: Update, context) -> None:
    if update.message:
        lang = await stored_language(update, detect_language(update))
        await update.message.reply_text(welcome_text(lang), parse_mode="Markdown")


async def handle_language(update: Update, context) -> None:
    """Show or update the user's persistent response-language preference."""
    if update.message is None or update.effective_user is None:
        return
    detected_lang = detect_language(update)
    user = await ensure_user(update, detected_lang)
    if user is None:
        return
    current_lang = getattr(user, "preferred_lang", "") or detected_lang
    requested = " ".join(getattr(context, "args", ()) or ())
    if requested:
        lang = normalize_language(requested)
        if lang is None:
            await update.message.reply_text(
                LANGUAGE_USAGE.get(current_lang, LANGUAGE_USAGE["zh-TW"]),
                parse_mode="Markdown",
                reply_markup=language_markup(),
            )
            return
        await users.update_user_preferred_lang(user.user_id, lang)
        await update.message.reply_text(LANGUAGE_SAVED[lang])
        return
    await update.message.reply_text(
        LANGUAGE_PROMPTS.get(current_lang, LANGUAGE_PROMPTS["zh-TW"]),
        reply_markup=language_markup(),
    )


async def handle_privacy(update: Update, context) -> None:
    """Show the current-state notice without creating identity or conversation rows."""
    del context
    if update.message:
        lang = await stored_language(update, detect_language(update))
        await update.message.reply_text(privacy_notice(lang))


async def post_init(application: Application) -> None:
    await init_db()
    bot_user = await application.bot.get_me()
    if settings.webhook_url:
        await start_operations(
            application,
            listen=settings.webhook_listen,
            port=settings.port,
            upstream_port=settings.webhook_internal_port,
        )
    logger.info("bot started username=%s", bot_user.username)


def build_application() -> Application:
    if not settings.bot_token:
        raise ValueError("BOT_TOKEN is not configured")
    validate_affine_configuration(settings)
    app = (
        Application.builder()
        .token(settings.bot_token)
        .post_init(post_init)
        .post_stop(stop_operations)
        .build()
    )
    app.add_error_handler(handle_application_error)
    private = filters.ChatType.PRIVATE
    app.add_handler(CommandHandler("start", handle_start, filters=private))
    app.add_handler(
        CommandHandler(("language", "lang"), handle_language, filters=private)
    )
    app.add_handler(CommandHandler("privacy", handle_privacy, filters=private))
    app.add_handler(
        CommandHandler(("email", "verify"), handle_email_shelved, filters=private)
    )
    app.add_handler(CommandHandler("grant", handle_grant, filters=private))
    app.add_handler(CommandHandler("block", handle_block, filters=private))
    app.add_handler(CommandHandler("unblock", handle_unblock, filters=private))
    app.add_handler(CommandHandler("whoami", handle_whoami, filters=private))
    app.add_handler(
        CommandHandler(("status", "update_values"), handle_admin_command, filters=private)
    )
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & filters.ChatType.PRIVATE, handle_message))
    app.add_handler(MessageHandler(filters.TEXT & filters.ChatType.GROUPS, handle_group_message))
    return app


def run() -> None:
    setup_logging()
    validate_webhook_configuration(
        settings.webhook_url,
        settings.webhook_secret_token,
    )
    app = build_application()
    if settings.webhook_url:
        if settings.webhook_internal_port == settings.port:
            raise ValueError("WEBHOOK_INTERNAL_PORT must differ from PORT")
        logger.info(
            "webhook mode enabled proxy=%s:%s internal=127.0.0.1:%s",
            settings.webhook_listen,
            settings.port,
            settings.webhook_internal_port,
        )
        app.run_webhook(
            listen="127.0.0.1",
            port=settings.webhook_internal_port,
            webhook_url=settings.webhook_url,
            url_path="/webhook",
            secret_token=settings.webhook_secret_token,
        )
    else:
        app.run_polling(allowed_updates=Update.ALL_TYPES)
