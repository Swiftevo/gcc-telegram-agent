"""Public application entry is available without Q&A membership."""

from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from gcc_agent.access.handler import send_limited_welcome
from gcc_agent.access.messages import welcome_text
from gcc_agent.telegram.app import handle_start


class ApplicationEntryTests(IsolatedAsyncioTestCase):
    def assert_entry(self, message, lang):
        message.reply_text.assert_awaited_once()
        call = message.reply_text.await_args
        self.assertEqual(call.args[0], welcome_text(lang))
        keyboard = call.kwargs["reply_markup"].inline_keyboard
        self.assertEqual(len(keyboard), 4)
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
        self.assertEqual(tuple((row[0].text, row[0].url) for row in keyboard[1:]), expected_links)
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
