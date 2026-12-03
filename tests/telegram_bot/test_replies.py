"""Delivery regressions without calling Telegram or the language model."""

from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from telegram.error import BadRequest, TimedOut

from gcc_agent.telegram.replies import reply_safely, split_reply


class ReplyTests(IsolatedAsyncioTestCase):
    async def test_valid_markdown_keeps_markup(self):
        message = SimpleNamespace(reply_text=AsyncMock())
        await reply_safely(message, "*hello*", parse_mode="Markdown", reply_markup="button")
        message.reply_text.assert_awaited_once_with(
            "*hello*", parse_mode="Markdown", reply_markup="button")

    async def test_parse_error_retries_same_text_as_plain_text(self):
        message = SimpleNamespace(reply_text=AsyncMock(side_effect=[
            BadRequest("Can't parse entities: can't find end of the entity"), None]))
        await reply_safely(message, "broken_*", parse_mode="Markdown", reply_markup="button")
        self.assertEqual(message.reply_text.await_count, 2)
        self.assertEqual(message.reply_text.await_args.args[0], "broken_*")
        self.assertEqual(message.reply_text.await_args.kwargs,
                         {"parse_mode": None, "reply_markup": "button"})

    async def test_other_failures_are_never_retried(self):
        for error, mode in ((TimedOut(), "Markdown"),
                            (BadRequest("Chat not found"), "Markdown"),
                            (BadRequest("Can't parse entities"), None)):
            with self.subTest(error=type(error), mode=mode):
                message = SimpleNamespace(reply_text=AsyncMock(side_effect=error))
                with self.assertRaises(type(error)):
                    await reply_safely(message, "hello", parse_mode=mode)
                self.assertEqual(message.reply_text.await_count, 1)

    async def test_long_answer_keeps_all_text_and_final_button(self):
        text = "*" + "中文😀" * 2500 + "*\nhttps://example.com/source_name"
        message = SimpleNamespace(reply_text=AsyncMock())
        await reply_safely(message, text, parse_mode="Markdown", reply_markup="button")
        calls = message.reply_text.await_args_list
        self.assertGreater(len(calls), 1)
        self.assertEqual("".join(call.args[0] for call in calls), text)
        for call in calls:
            self.assertLessEqual(len(call.args[0].encode("utf-16-le")) // 2, 4000)
            self.assertIsNone(call.kwargs["parse_mode"])
        self.assertTrue(all(call.kwargs["reply_markup"] is None for call in calls[:-1]))
        self.assertEqual(calls[-1].kwargs["reply_markup"], "button")

    async def test_exact_length_and_emoji_boundary(self):
        for text in ("a" * 4000, "a" * 3999 + "😀tail", "😀" * 4000):
            parts = split_reply(text)
            self.assertEqual("".join(parts), text)
            self.assertTrue(all(0 < len(p.encode("utf-16-le")) // 2 <= 4000 for p in parts))
        self.assertEqual(split_reply("a" * 4000), ["a" * 4000])

    async def test_source_url_crossing_utf16_boundary_stays_clickable(self):
        url = "https://example.com/reports/public_goods?year=2026&lang=zh"
        for prefix in ("a" * 3980 + "\n來源：", "word " * 797,
                       "😀" * 1990 + "來源：", "a" * 3980 + "\n" + "b" * 25):
            with self.subTest(prefix=prefix[-30:]):
                text = prefix + url + "\nsource footer"
                message = SimpleNamespace(reply_text=AsyncMock())
                await reply_safely(message, text, parse_mode="Markdown")
                chunks = [call.args[0] for call in message.reply_text.await_args_list]
                self.assertGreater(len(chunks), 1)
                self.assertEqual("".join(chunks), text)
                self.assertEqual(sum(url in chunk for chunk in chunks), 1)
                self.assertTrue(all(len(c.encode("utf-16-le")) // 2 <= 4000 for c in chunks))
                self.assertTrue(all(call.kwargs["parse_mode"] is None
                                    for call in message.reply_text.await_args_list))

    async def test_line_then_word_boundaries_and_oversized_token(self):
        first_line = "a" * 3500 + "\n"
        text = first_line + "short word " * 100
        self.assertEqual(split_reply(text)[0], first_line)
        text = "word " * 1000
        self.assertTrue(all(chunk.endswith(" ") for chunk in split_reply(text)[:-1]))
        text = "😀" * 4500
        chunks = split_reply(text)
        self.assertEqual("".join(chunks), text)
        self.assertTrue(all(len(c.encode("utf-16-le")) // 2 <= 4000 for c in chunks))

    async def test_failed_later_part_does_not_resend_previous_parts(self):
        message = SimpleNamespace(reply_text=AsyncMock(side_effect=[None, TimedOut()]))
        with self.assertRaises(TimedOut):
            await reply_safely(message, "a" * 8001, parse_mode="Markdown")
        self.assertEqual(message.reply_text.await_count, 2)

    async def test_handler_saves_complete_answer_only_after_delivery(self):
        from gcc_agent.common.models import Session
        from gcc_agent.qa.handler import handle_general
        for fail in (False, True):
            with self.subTest(fail=fail):
                message = SimpleNamespace(text="hello", reply_text=AsyncMock(
                    side_effect=TimedOut() if fail else None))
                guard = SimpleNamespace(lang="en", user=SimpleNamespace(user_id=2))
                with (patch("gcc_agent.qa.handler.get_session", new=AsyncMock(return_value=Session(user_id=2))),
                      patch("gcc_agent.qa.handler.check_link_first", return_value=SimpleNamespace(matched=False)),
                      patch("gcc_agent.qa.handler.select_bot_qa_case_records", return_value=[]),
                      patch("gcc_agent.qa.handler.call_ai", new=AsyncMock(return_value=("answer " * 1000, 50))),
                      patch("gcc_agent.qa.handler.save_exchange", new=AsyncMock()) as saved):
                    if fail:
                        with self.assertRaises(TimedOut):
                            await handle_general(SimpleNamespace(message=message), SimpleNamespace(), guard)
                        saved.assert_not_awaited()
                    else:
                        await handle_general(SimpleNamespace(message=message), SimpleNamespace(), guard)
                        self.assertEqual(saved.await_args.args[3], "".join(
                            call.args[0] for call in message.reply_text.await_args_list))
                        self.assertIn("answer " * 1000, saved.await_args.args[3])
