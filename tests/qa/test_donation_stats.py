"""Homepage statistics stay distinct from report history and payment evidence."""

import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from gcc_agent.common.models import Session
from gcc_agent.qa.donation_stats import load_approved_homepage
from gcc_agent.qa.handler import handle_general
from gcc_agent.qa.prompts import check_link_first


class DonationStatsTests(unittest.TestCase):
    def test_snapshot_is_reviewed_and_matches_official_homepage(self):
        data = load_approved_homepage()
        self.assertIsNotNone(data)
        self.assertEqual("https://www.gccofficial.org/", data["source"]["url"])
        self.assertIsNone(data["source"]["stated_period"])
        self.assertEqual("$1.15M+", data["headline"]["donation_amount_usd"])
        self.assertEqual("45+", data["headline"]["project_count"])
        self.assertEqual(26, data["headline"]["operating_cost_ratio_percent"])
        self.assertEqual([292, 236.3, 252.4, 193.2, 20, 160], [row["amount_usd_k"] for row in data["categories"]])
        self.assertEqual([26, 10, 209, 269, 525], [row["amount_usd_k"] for row in data["regions"]])

    def test_homepage_answers_include_source_and_period_boundary(self):
        for question, lang in (
            ("GCC 捐贈了多少？", "zh-TW"),
            ("GCC 官网捐赠数据是多少？", "zh-CN"),
            ("How much has GCC donated?", "en"),
        ):
            with self.subTest(question=question):
                result = check_link_first(question, lang)
                self.assertEqual("official_donation_stats", result.link_type)
                self.assertIn("$1.15M+", result.reply)
                self.assertIn("2026", result.reply)
                self.assertIn("https://www.gccofficial.org/", result.reply)
                self.assertNotIn("63 個", result.reply)
                self.assertNotIn("1.6", result.reply)

    def test_categories_regions_and_donors_keep_meanings(self):
        categories = check_link_first("GCC 分類捐贈金額和里程碑完成率？", "zh-TW")
        self.assertEqual("official_donation_stats", categories.link_type)
        for figure in ("292K USD", "236.3K USD", "252.4K USD", "193.2K USD", "20K USD", "160K USD", "89.6%", "92.9%", "82.7%"):
            self.assertIn(figure, categories.reply)
        self.assertIn("未統計", categories.reply)
        regions = check_link_first("GCC 2026 地區捐贈金額？", "zh-TW")
        self.assertEqual("official_donation_stats", regions.link_type)
        for figure in ("26K USD", "10K USD", "209K USD", "269K USD", "525K USD"):
            self.assertIn(figure, regions.reply)
        self.assertIn("不能自行加總", regions.reply)
        donors = check_link_first("GCC 捐贈人次多少？", "zh-TW")
        self.assertIn("人次不等於獨立捐贈人數", donors.reply)

    def test_history_and_donation_instructions_keep_their_routes(self):
        self.assertTrue(check_link_first("GCC 歷史總捐贈了多少？").link_type.startswith("history_"))
        self.assertTrue(check_link_first("報告中的兩年捐贈數據是多少？").link_type.startswith("history_"))
        self.assertEqual("history_gcc-historical-project-count", check_link_first("GCC 資助過多少項目？").link_type)
        self.assertEqual("official_donation_stats", check_link_first("GCC 2026 資助多少項目？").link_type)
        self.assertEqual("donate", check_link_first("如何向 GCC 捐贈？").link_type)
        self.assertEqual("payment_destination", check_link_first("GCC 捐款地址是甚麼？").link_type)
        self.assertEqual("canonical_case", check_link_first("OSKey 捐贈金額多少？").link_type)

    def test_cross_period_question_does_not_subtract_incompatible_figures(self):
        result = check_link_first("GCC 2023–2025 報告與 2026 官網地區捐贈數據增長多少？", "zh-TW")
        self.assertEqual("official_donation_stats", result.link_type)
        self.assertIn("不能直接計算增長", result.reply)
        self.assertIn("drive.google.com", result.reply)
        self.assertIn("gccofficial.org", result.reply)

    def test_unapproved_snapshot_fails_closed(self):
        with patch("gcc_agent.qa.donation_stats.load_approved_homepage", return_value=None):
            result = check_link_first("GCC 捐贈了多少？", "zh-TW")
        self.assertEqual("official_donation_stats", result.link_type)
        self.assertNotIn("$1.15M+", result.reply)
        self.assertIn("暫時無法核對", result.reply)


class DonationHandlerTests(unittest.IsolatedAsyncioTestCase):
    async def test_private_and_group_use_fixed_plain_text_without_ai(self):
        for scope_type in ("private", "group"):
            with self.subTest(scope_type=scope_type):
                update = MagicMock()
                update.message.text = "GCC 2026 地區捐贈金額？"
                update.message.reply_text = AsyncMock()
                guard = SimpleNamespace(lang="zh-TW", user=SimpleNamespace(user_id=123))
                with (
                    patch("gcc_agent.qa.handler.get_session", new=AsyncMock(return_value=Session(user_id=123))),
                    patch("gcc_agent.qa.handler.save_exchange", new=AsyncMock()),
                    patch("gcc_agent.qa.handler.call_ai", new=AsyncMock()) as call_ai,
                ):
                    await handle_general(update, MagicMock(), guard, scope_type=scope_type, scope_id=-100123 if scope_type == "group" else 123)
                answer = update.message.reply_text.await_args
                self.assertIn("525K USD", answer.args[0])
                self.assertIsNone(answer.kwargs["parse_mode"])
                self.assertIsNone(answer.kwargs["reply_markup"])
                call_ai.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
