"""Admin commands bypass Q&A eligibility while retaining explicit authorization."""

import os
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

from gcc_agent.access.handler import is_management_operator
from gcc_agent.admin.permissions import may_use_admin_commands
from gcc_agent.common.persistence import database, users
from gcc_agent.config import Settings
from gcc_agent.telegram.app import build_application, handle_admin_command


def update_for(user_id: int, text: str):
    return SimpleNamespace(
        message=SimpleNamespace(text=text, reply_text=AsyncMock()),
        effective_user=SimpleNamespace(
            id=user_id, username=f"user{user_id}", first_name="Admin",
            language_code="zh-hk", is_bot=False,
        ),
        effective_chat=SimpleNamespace(type="private"),
    )


class AdminCommandTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = str(Path(self.temp.name) / "admin-commands.db")
        await database.init_db()

    async def asyncTearDown(self):
        database.DB_PATH = self.original_db_path
        self.temp.cleanup()

    def test_extra_admin_config_is_strict_and_deduplicated(self):
        with patch.dict(os.environ, {"ADMIN_COMMAND_USER_IDS": "2, 3,2"}):
            self.assertEqual(Settings().admin_command_user_ids, (2, 3))
        with patch.dict(os.environ, {"ADMIN_COMMAND_USER_IDS": ""}):
            self.assertEqual(Settings().admin_command_user_ids, ())
        for invalid in ("2,,3", "2,abc", "0", "-4", "2;3"):
            with self.subTest(value=invalid):
                with patch.dict(os.environ, {"ADMIN_COMMAND_USER_IDS": invalid}):
                    with self.assertRaises(ValueError):
                        Settings()

    def test_commands_are_registered_before_general_private_messages(self):
        with patch("gcc_agent.telegram.app.settings", SimpleNamespace(bot_token="123456:abcdefghijklmnopqrstuvwxyzABCDEFGH")):
            application = build_application()
        handlers = list(application.handlers[0])
        commands = [handler for handler in handlers if "status" in (getattr(handler, "commands", ()) or ())]
        self.assertEqual(len(commands), 1)
        self.assertIs(commands[0].callback, handle_admin_command)
        self.assertIn("update_values", commands[0].commands)
        self.assertLess(handlers.index(commands[0]), next(
            i for i, handler in enumerate(handlers)
            if handler.callback.__name__ == "handle_message"
        ))

    async def test_original_admin_works_without_membership_or_quota(self):
        config = SimpleNamespace(admin_user_id=1, admin_command_user_ids=())
        await users.get_or_create_user(1)
        async with database.connect() as db:
            await db.execute("UPDATE users SET daily_count=20 WHERE user_id=1")
            await db.commit()
        with patch("gcc_agent.admin.permissions.settings", config):
            with patch("gcc_agent.access.guard.verify_group_membership", new_callable=AsyncMock) as membership:
                with patch("gcc_agent.access.guard.users.try_increment_daily_count", new_callable=AsyncMock) as increment:
                    with patch("gcc_agent.admin.handler.handle_status", new_callable=AsyncMock) as status:
                        with patch("gcc_agent.admin.handler.handle_update_values", new_callable=AsyncMock) as reload_values:
                            for command in ("/status", "/update_values"):
                                update = update_for(1, command)
                                await handle_admin_command(update, SimpleNamespace())
                                update.message.reply_text.assert_not_awaited()
                            self.assertEqual(status.await_count, 1)
                            self.assertEqual(reload_values.await_count, 1)
                    membership.assert_not_awaited()
                    increment.assert_not_awaited()
        self.assertEqual((await users.get_user(1)).daily_count, 20)

    async def test_add_remove_and_unauthorized_admins(self):
        additional = SimpleNamespace(admin_user_id=1, admin_command_user_ids=(2,))
        with patch("gcc_agent.admin.permissions.settings", additional):
            self.assertTrue(may_use_admin_commands(2))
            with patch("gcc_agent.admin.handler.handle_status", new_callable=AsyncMock) as status:
                await handle_admin_command(update_for(2, "/status"), SimpleNamespace())
                status.assert_awaited_once()
            with patch("gcc_agent.access.handler.settings", additional):
                self.assertFalse(is_management_operator(2))

        removed = SimpleNamespace(admin_user_id=1, admin_command_user_ids=())
        with patch("gcc_agent.admin.permissions.settings", removed):
            self.assertFalse(may_use_admin_commands(2))
            with patch("gcc_agent.admin.handler.handle_status", new_callable=AsyncMock) as status:
                for user_id in (2, 3):
                    update = update_for(user_id, "/status")
                    await handle_admin_command(update, SimpleNamespace())
                    self.assertIn("指定管理員", update.message.reply_text.await_args.args[0])
                status.assert_not_awaited()
        self.assertIsNone(await users.get_user(3))

    async def test_blocked_admin_and_non_private_call_are_denied(self):
        config = SimpleNamespace(admin_user_id=1, admin_command_user_ids=(2,))
        await users.get_or_create_user(2)
        await users.set_user_blocked(2, True)
        with patch("gcc_agent.admin.permissions.settings", config):
            with patch("gcc_agent.admin.handler.handle_status", new_callable=AsyncMock) as status:
                blocked = update_for(2, "/status")
                await handle_admin_command(blocked, SimpleNamespace())
                self.assertIn("無法使用", blocked.message.reply_text.await_args.args[0])
                group = update_for(1, "/status")
                group.effective_chat.type = "group"
                await handle_admin_command(group, SimpleNamespace())
                status.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
