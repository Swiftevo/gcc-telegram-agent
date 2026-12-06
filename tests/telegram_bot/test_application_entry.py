"""Public application entry is available without Q&A membership."""

from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from gcc_agent.access.handler import send_limited_welcome
from gcc_agent.access.messages import welcome_text
from gcc_agent.telegram.app import handle_start


class ApplicationEntryTests(IsolatedAsyncioTestCase):
    def assert_entry(self, message, lang, staff=False):
        message.reply_text.assert_awaited_once()
        call = message.reply_text.await_args
        self.assertEqual(call.args[0], welcome_text(lang))
        keyboard = call.kwargs["reply_markup"].inline_keyboard
        self.assertEqual(len(keyboard), 4 if staff else 1)
        self.assertTrue(all(len(row) == 1 for row in keyboard))
        self.assertEqual(len(keyboard[0]), 1)
        button = keyboard[0][0]
        self.assertEqual(button.url, "https://www.gccofficial.org/application/special")
        self.assertIsNone(button.callback_data)
        expected_links = (
            ("GCC文件系统", "https://docs.gccofficial.org/workspace/6a9df8b8-d4ad-43d0-9e8f-ebfb838c22d5/all"),
            ("填写贡献用trace", "https://trace.gccofficial.org/login"),
            ("GCC内部协作门户", "https://portal.gccofficial.org/"),
        )
        self.assertEqual(tuple((row[0].text, row[0].url) for row in keyboard[1:]), expected_links if staff else ())
        self.assertTrue(all(row[0].callback_data is None for row in keyboard))

        self.assertEqual(button.text, {
            "zh-CN": "📋 查看官方申请表",
            "zh-TW": "📋 查看官方申請表",
            "en": "📋 View official application forms",
        }[lang])

    async def test_start_uses_saved_language_without_membership_gate(self):
        for lang in ("zh-CN", "zh-TW", "en"):
            with self.subTest(lang=lang):
                message = SimpleNamespace(reply_text=AsyncMock())
                update = SimpleNamespace(message=message,
                                         effective_user=SimpleNamespace(language_code="en"))
                with (patch("gcc_agent.telegram.app.stored_language", new=AsyncMock(return_value=lang)),
                      patch("gcc_agent.telegram.app.run_guard", new=AsyncMock()) as guard):
                    await handle_start(update, SimpleNamespace())
                guard.assert_not_awaited()
                self.assert_entry(message, lang)

    async def test_nonmember_welcome_also_has_direct_application_button(self):
        for lang in ("zh-CN", "zh-TW", "en"):
            with self.subTest(lang=lang):
                message = SimpleNamespace(reply_text=AsyncMock())
                await send_limited_welcome(SimpleNamespace(message=message), None, lang)
                self.assert_entry(message, lang)

    async def test_missing_message_is_ignored(self):
        await handle_start(SimpleNamespace(message=None), SimpleNamespace())
        await send_limited_welcome(SimpleNamespace(message=None), None, "en")


class StaffNavigationTests(IsolatedAsyncioTestCase):
    assert_entry = ApplicationEntryTests.assert_entry
    async def test_both_welcome_paths_use_verified_telegram_id_only(self):
        for staff_ids in (frozenset(), frozenset({42})):
            for user_id in (42, 99, None):
                for lang in ("zh-CN", "zh-TW", "en"):
                    for entry in ("start", "limited"):
                        with self.subTest(staff_ids=staff_ids, user_id=user_id, lang=lang, entry=entry):
                            message = SimpleNamespace(reply_text=AsyncMock())
                            update = SimpleNamespace(message=message, effective_user=SimpleNamespace(
                                id=user_id, language_code="en", username="staff"))
                            with (patch("gcc_agent.telegram.navigation.settings",
                                        SimpleNamespace(staff_user_ids=staff_ids, admin_user_id=99)),
                                  patch("gcc_agent.telegram.app.stored_language", new=AsyncMock(return_value=lang))):
                                if entry == "start":
                                    await handle_start(update, None)
                                else:
                                    # Stored role and ID must not override the sender's real ID.
                                    await send_limited_welcome(update, SimpleNamespace(
                                        user_id=42, access_level="gcc_member", is_group_member=True), lang)
                            self.assert_entry(message, lang, staff=user_id in staff_ids)

    def test_staff_list_requires_explicit_positive_numeric_ids(self):
        from gcc_agent.config import _parse_staff_ids
        self.assertEqual(_parse_staff_ids(""), frozenset())
        self.assertEqual(_parse_staff_ids("42, 99,42"), frozenset({42, 99}))
        for value in ("@staff", "42,", "42,invalid", "-42", "0", "42;99", "４２"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _parse_staff_ids(value)


class StaffGroupNavigationTests(IsolatedAsyncioTestCase):
    async def test_current_membership_is_checked_for_each_welcome_path(self):
        for entry in ("start", "limited"):
            for status, is_member, expected in (
                ("member", True, 4), ("administrator", True, 4), ("creator", True, 4),
                ("restricted", True, 4), ("restricted", False, 1), ("left", False, 1),
                ("kicked", False, 1), ("unknown", True, 1),
            ):
                with self.subTest(entry=entry, status=status, is_member=is_member):
                    bot = SimpleNamespace(get_chat_member=AsyncMock(return_value=SimpleNamespace(
                        status=status, is_member=is_member)))
                    message = SimpleNamespace(reply_text=AsyncMock())
                    update = SimpleNamespace(message=message, effective_user=SimpleNamespace(id=42, language_code="en"))
                    with (patch("gcc_agent.telegram.navigation.settings", SimpleNamespace(
                        staff_group_id=-123, staff_user_ids=frozenset(), gcc_group_id=-999)),
                          patch("gcc_agent.telegram.app.stored_language", new=AsyncMock(return_value="en"))):
                        if entry == "start":
                            await handle_start(update, SimpleNamespace(bot=bot))
                        else:
                            await send_limited_welcome(update, None, "en", SimpleNamespace(bot=bot))
                    bot.get_chat_member.assert_awaited_once_with(-123, 42)
                    self.assertEqual(len(message.reply_text.await_args.kwargs["reply_markup"].inline_keyboard), expected)

    async def test_departure_and_failure_do_not_reuse_old_membership(self):
        from gcc_agent.telegram.navigation import make_verified_welcome_markup
        bot = SimpleNamespace(get_chat_member=AsyncMock(side_effect=[
            SimpleNamespace(status="member"), SimpleNamespace(status="left"),
            RuntimeError("unavailable"), TimeoutError(),
        ]))
        with patch("gcc_agent.telegram.navigation.settings", SimpleNamespace(
            staff_group_id=-123, staff_user_ids=frozenset())):
            for expected in (4, 1, 1, 1):
                markup = await make_verified_welcome_markup("en", user_id=42, bot=bot)
                self.assertEqual(len(markup.inline_keyboard), expected)

    async def test_default_public_missing_identity_and_backup_list(self):
        from gcc_agent.telegram.navigation import make_verified_welcome_markup
        for group, ids, uid, expected in (
            (0, frozenset(), 42, 1), (123, frozenset(), 42, 1),
            (-123, frozenset(), None, 1), (-123, frozenset(), "42", 1),
            (-123, frozenset({42}), 42, 4),
        ):
            with self.subTest(group=group, ids=ids, uid=uid):
                bot = SimpleNamespace(get_chat_member=AsyncMock())
                with patch("gcc_agent.telegram.navigation.settings", SimpleNamespace(
                    staff_group_id=group, staff_user_ids=ids)):
                    markup = await make_verified_welcome_markup("en", user_id=uid, bot=bot)
                self.assertEqual(len(markup.inline_keyboard), expected)
                bot.get_chat_member.assert_not_awaited()
