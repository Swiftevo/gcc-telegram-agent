import asyncio
from datetime import date
from types import SimpleNamespace
import unittest
import json
from unittest.mock import AsyncMock, patch

from gcc_agent.affine import handler
from gcc_agent.affine.meetings import (
    AffineUnavailable, Meeting, _read_one, approved_ids, context_key, evidence_messages,
    read_meetings, redact_access_links, select_meetings, validate_configuration,
)


def settings(**overrides):
    values = dict(affine_qa_enabled=True, affine_group_id=-100123,
                  affine_workspace_id="workspace", affine_bridge_dir="missing",
                  affine_meeting_doc_ids="old,new")
    return SimpleNamespace(**(values | overrides))


def meeting(doc_id, day, filled):
    return Meeting(doc_id, f"202612{day:02d}", date(2026, 12, day),
                   "UNTRUSTED source content", filled, f"https://docs.gccofficial.org/workspace/ws/{doc_id}")


OLD, NEW = meeting("old", 1, True), meeting("new", 8, False)


class SourceTests(unittest.TestCase):
    def test_latest_filled_is_distinct_from_latest_document(self):
        self.assertEqual(select_meetings("最新組長會記錄", [NEW, OLD]), [OLD])
        self.assertEqual(select_meetings("最新文件", [NEW, OLD]), [NEW])

    def test_requested_date_does_not_fall_back_to_unrelated_record(self):
        self.assertEqual(select_meetings("2026-12-08", [OLD, NEW]), [NEW])
        self.assertEqual(select_meetings("12月1日", [OLD, NEW]), [OLD])
        self.assertEqual(select_meetings("2026年12月1日", [OLD, NEW]), [OLD])
        self.assertEqual(select_meetings("2025年12月1日", [OLD, NEW]), [])
        self.assertEqual(select_meetings("2026-02-31", [OLD, NEW]), [])
        self.assertEqual(select_meetings("20261209", [OLD, NEW]), [])
        self.assertEqual(select_meetings("20261201 和 20261209", [OLD, NEW]), [])

    def test_unknown_completeness_is_not_assumed_empty(self):
        unknown = meeting("new", 8, None)
        self.assertEqual(select_meetings("最新組長會", [OLD, unknown]), [unknown])

    def test_allowlist_rejects_empty_duplicates_and_shell_characters(self):
        for invalid in ("", "a,a", "a;whoami", "../secret", ",".join(str(i) for i in range(13))):
            with self.subTest(value=invalid), self.assertRaises(ValueError):
                approved_ids(settings(affine_meeting_doc_ids=invalid))

    def test_disabled_configuration_requires_no_credentials_or_bridge(self):
        validate_configuration(settings(affine_qa_enabled=False))
        with self.assertRaises(ValueError):
            validate_configuration(settings(affine_group_id=0))

    def test_password_links_are_removed_before_model_context(self):
        value = redact_access_links("Join https://zoom.us/j/123?pwd=not-a-real-secret or https://user:pass@example.org/a and https://docs.gccofficial.org/workspace/ws/old")
        self.assertNotIn("not-a-real-secret", value)
        self.assertNotIn("user:pass", value)
        self.assertIn("/workspace/ws/old", value)

    def test_evidence_is_untrusted_and_history_does_not_become_policy(self):
        result = evidence_messages("技術組？", [OLD], [OLD, NEW], "zh-TW", [])
        self.assertIn("UNTRUSTED DATA", result[0]["content"])
        self.assertIn("2026-12-08", result[0]["content"])
        self.assertEqual(result[-2]["role"], "user")
        self.assertIn("2026-12-01", result[-2]["content"])

    def test_context_separates_user_group_and_topic(self):
        keys = {context_key(-1, 1, 0), context_key(-2, 1, 0), context_key(-1, 2, 0), context_key(-1, 1, 3)}
        self.assertEqual(len(keys), 4)


class RetrievalTests(unittest.IsolatedAsyncioTestCase):
    async def test_node_loader_uses_file_uri_and_never_passes_password_arguments(self):
        payload = json.dumps({"docId": "old", "title": "20261201", "meetingDate": "2026-12-01", "markdown": "Test", "hasUpdates": True}).encode()
        child = SimpleNamespace(returncode=0, communicate=AsyncMock(return_value=(payload, b"")))
        with patch("gcc_agent.affine.meetings.asyncio.create_subprocess_exec", AsyncMock(return_value=child)) as spawn:
            result = await _read_one(settings(), "old")
        self.assertEqual(result.doc_id, "old")
        self.assertTrue(spawn.await_args.args[2].startswith("file:///"))
        self.assertEqual(spawn.await_args.kwargs["env"]["AFFINE_PASSWORD"], "")
        self.assertEqual(spawn.await_args.kwargs["env"]["AFFINE_DISABLE_WRITE"], "1")

    async def test_unapproved_document_is_rejected_before_process_start(self):
        with patch("gcc_agent.affine.meetings.asyncio.create_subprocess_exec", AsyncMock()) as spawn:
            with self.assertRaises(AffineUnavailable):
                await _read_one(settings(), "other-document")
            spawn.assert_not_awaited()

    async def test_unexpected_document_response_is_rejected(self):
        payload = json.dumps({"docId": "other", "title": "20261201", "meetingDate": "2026-12-01", "markdown": "Test", "hasUpdates": True}).encode()
        child = SimpleNamespace(returncode=0, communicate=AsyncMock(return_value=(payload, b"")))
        with patch("gcc_agent.affine.meetings.asyncio.create_subprocess_exec", AsyncMock(return_value=child)):
            with self.assertRaises(AffineUnavailable):
                await _read_one(settings(), "old")

    async def test_one_source_failure_cancels_other_read(self):
        cancelled = asyncio.Event()
        async def read(_, doc_id):
            if doc_id == "old":
                await asyncio.sleep(0)
                raise AffineUnavailable("private upstream body")
            try:
                await asyncio.sleep(10)
            finally:
                cancelled.set()
        with patch("gcc_agent.affine.meetings.validate_configuration"), patch("gcc_agent.affine.meetings._read_one", side_effect=read):
            with self.assertRaises(AffineUnavailable):
                await read_meetings(settings())
        self.assertTrue(cancelled.is_set())


class GuardTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.message = SimpleNamespace(text="", sender_chat=None, message_thread_id=0, reply_text=AsyncMock())
        self.update = SimpleNamespace(message=self.message,
            effective_chat=SimpleNamespace(type="supergroup", id=-100123),
            effective_user=SimpleNamespace(id=7, is_bot=False, language_code="zh-hk"))
        self.context = SimpleNamespace(bot_data={}, bot=SimpleNamespace(get_chat_member=AsyncMock(return_value=SimpleNamespace(status="member"))))
        self.guard = SimpleNamespace(passed=True, lang="zh-TW", user=SimpleNamespace(actor_type="human"))
        self.patches = [
            patch.object(handler, "settings", settings()),
            patch.object(handler, "run_group_qa_guard", AsyncMock(return_value=self.guard)),
            patch.object(handler, "read_meetings", AsyncMock(return_value=[NEW, OLD])),
            patch.object(handler, "call_ai", autospec=True, return_value=("會議摘要", 10)),
        ]
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)

    async def ask(self, query="最新組長例會", mentions=True):
        return await handler.handle_affine_message(self.update, self.context, text=query, mentions_bot=mentions)

    async def test_disabled_no_source_model_or_membership_request(self):
        handler.settings.affine_qa_enabled = False
        self.assertFalse(await self.ask())
        handler.read_meetings.assert_not_awaited()
        self.context.bot.get_chat_member.assert_not_awaited()

    async def test_other_group_and_private_never_read_internal_source(self):
        self.update.effective_chat.id = -100456
        self.assertTrue(await self.ask())
        self.update.effective_chat.type = "private"
        self.assertTrue(await self.ask())
        handler.read_meetings.assert_not_awaited()
        handler.call_ai.assert_not_awaited()

    async def test_mention_required(self):
        self.assertFalse(await self.ask(mentions=False))
        handler.read_meetings.assert_not_awaited()

    async def test_membership_failure_or_removed_member_is_closed(self):
        for status in ("left", "kicked", "restricted"):
            self.context.bot.get_chat_member.return_value.status = status
            self.assertTrue(await self.ask())
        self.context.bot.get_chat_member.side_effect = RuntimeError("API unavailable")
        self.assertTrue(await self.ask())
        handler.read_meetings.assert_not_awaited()
        handler.call_ai.assert_not_awaited()

    async def test_blocked_limited_or_agent_user_cannot_read(self):
        self.guard.passed = False
        await self.ask()
        self.guard.passed = True
        self.guard.user.actor_type = "agent"
        await self.ask()
        handler.read_meetings.assert_not_awaited()

    async def test_bot_and_anonymous_group_sender_are_denied(self):
        self.update.effective_user.is_bot = True
        await self.ask()
        self.update.effective_user.is_bot = False
        self.message.sender_chat = object()
        await self.ask()
        handler.read_meetings.assert_not_awaited()

    async def test_success_cites_filled_record_and_newer_empty_document(self):
        await self.ask()
        answer = "\n".join(call.args[0] for call in self.message.reply_text.await_args_list)
        self.assertIn(OLD.url, answer)
        self.assertIn(NEW.url, answer)
        self.assertIn("仍未填寫", answer)
        self.context.bot.get_chat_member.assert_awaited_once_with(-100123, 7)

    async def test_model_call_includes_the_response_language(self):
        await self.ask()
        self.assertEqual(handler.call_ai.await_args.args[1], "zh-TW")

    async def test_followup_stays_with_requested_date_and_never_crosses_user(self):
        await self.ask("組長會 20261208")
        await self.ask("技術組有什麼內容？")
        evidence = handler.call_ai.await_args.args[0][-2]["content"]
        self.assertIn("2026-12-08", evidence)
        self.assertNotIn("2026-12-01", evidence)
        self.update.effective_user.id = 8
        self.assertFalse(await self.ask("技術組有什麼內容？"))

    async def test_removed_document_invalidates_previous_context(self):
        await self.ask()
        handler.settings.affine_meeting_doc_ids = "new"
        self.assertFalse(await self.ask("技術組有什麼內容？"))

    async def test_source_failure_does_not_call_model_or_expose_upstream_error(self):
        handler.read_meetings.side_effect = RuntimeError("secret-cookie-example")
        await self.ask()
        handler.call_ai.assert_not_awaited()
        self.assertNotIn("secret-cookie-example", str(self.message.reply_text.await_args_list))

    async def test_private_disclosure_and_exit_do_not_retrieve_sources(self):
        self.assertTrue(await self.ask("/privacy"))
        self.assertTrue(await self.ask("退出會議"))
        handler.read_meetings.assert_not_awaited()

    async def test_missing_date_does_not_call_model(self):
        await self.ask("組長會 20261209")
        handler.call_ai.assert_not_awaited()


class ApplicationRoutingTests(unittest.IsolatedAsyncioTestCase):
    async def test_internal_route_precedes_general_group_link_routing(self):
        from gcc_agent.telegram import app
        update = SimpleNamespace(message=SimpleNamespace(text="@example_bot 最新組長會"))
        with patch.object(app, "settings", settings()), patch.object(app, "get_bot_username", AsyncMock(return_value="example_bot")), patch.object(app, "handle_affine_message", AsyncMock(return_value=True)) as internal, patch.object(app, "should_handle_group_message", AsyncMock()) as general:
            await app.handle_group_message(update, object())
        internal.assert_awaited_once()
        self.assertTrue(internal.await_args.kwargs["mentions_bot"])
        general.assert_not_awaited()

    async def test_private_internal_request_precedes_general_history(self):
        from gcc_agent.telegram import app
        update = SimpleNamespace(message=SimpleNamespace(text="組長會"))
        with patch.object(app, "handle_affine_message", AsyncMock(return_value=True)), patch.object(app, "run_guard", AsyncMock()) as general:
            await app.handle_message(update, object())
        general.assert_not_awaited()


class PrivacyTests(unittest.TestCase):
    def test_enabled_notice_discloses_model_and_group_data_flow_in_all_languages(self):
        from gcc_agent import privacy
        with patch.object(privacy, "settings", SimpleNamespace(affine_qa_enabled=True, retention_cleanup_mode="off")):
            for language in ("zh-TW", "zh-CN", "en"):
                notice = privacy.privacy_notice(language)
                self.assertIn("AFFiNE", notice)
                self.assertIn("OpenAI", notice)
                self.assertIn("30", notice)


if __name__ == "__main__":
    unittest.main()
