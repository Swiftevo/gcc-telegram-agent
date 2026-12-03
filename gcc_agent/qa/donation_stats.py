"""Reviewed 2026 homepage donation figures, kept separate from historical reports."""

from dataclasses import dataclass
from pathlib import Path

import yaml

from gcc_agent.qa.messages import COMMUNITY_INVITE_FOOTER


DATA_PATH = Path(__file__).resolve().parents[2] / "data/gcc-donation-homepage.yaml"
SOURCE_URL = "https://www.gccofficial.org/"
HISTORY_URL = "https://drive.google.com/file/d/15HztLjCcUtatmknZuUZbjb1ifEojzKfR/view"
_LABELS = {
    "privacy_security": {"zh-TW": "隱私與安全", "en": "Privacy and security"},
    "developers_hackathons": {"zh-TW": "開發者與黑客松", "en": "Developers and hackathons"},
    "social_research": {"zh-TW": "社科人文研究", "en": "Social sciences and humanities"},
    "decentralized_governance": {"zh-TW": "去中心化治理", "en": "Decentralized governance"},
    "media_open_information": {"zh-TW": "媒體與開放信息", "en": "Media and open information"},
    "gitcoin_matching": {"zh-TW": "Gitcoin 配捐", "en": "Gitcoin matching"},
    "north_america": {"zh-TW": "北美", "en": "North America"},
    "latin_america": {"zh-TW": "拉美", "en": "Latin America"},
    "europe": {"zh-TW": "歐洲", "en": "Europe"},
    "other_asia": {"zh-TW": "其他亞洲地區", "en": "Other parts of Asia"},
    "china": {"zh-TW": "中國", "en": "China"},
}
_HISTORY = ("歷史", "历史", "過往", "过往", "報告", "报告", "2023", "2024", "2025", "historical", "history", "report")
_STATS = ("捐贈", "捐赠", "捐款", "捐助", "donation", "donated", "donations", "donor", "營運成本", "运营成本", "operating cost", "里程碑完成", "milestone completion")
_CATEGORY = ("分類", "分类", "類別", "类别", "category", "隱私與安全", "隐私与安全", "開發者與黑客松", "开发者与黑客松", "社科人文", "去中心化治理", "媒體與開放", "媒体与开放", "gitcoin", "matching")
_REGION = ("地區", "地区", "北美", "拉美", "歐洲", "欧洲", "亞洲", "亚洲", "中國", "中国", "region", "geograph")
_AMOUNT = ("多少", "幾多", "几多", "總額", "总额", "金額", "金额", "數據", "数据", "數字", "数字", "比例", "佔比", "占比", "完成率", "人次", "項目數", "项目数", "how much", "how many", "amount", "figure", "statistics", "stats", "percentage", "rate", "breakdown")
_ACTION = ("如何捐", "怎樣捐", "怎么捐", "捐贈地址", "捐赠地址", "捐款地址", "捐助地址", "where to donate", "how to donate", "send crypto")


@dataclass(frozen=True)
class DonationAnswer:
    matched: bool
    reply: str = ""


def _contains(text: str, terms: tuple[str, ...]) -> bool:
    return any(term in text for term in terms)


def _label(row: dict, lang: str) -> str:
    return _LABELS.get(row["id"], {}).get(lang, row["label"])


def _intent(question: str) -> str | None:
    value = question.casefold().strip()
    if not value or _contains(value, _ACTION):
        return None
    if _contains(value, _HISTORY):
        return None
    current_project_count = (
        "gcc" in value
        and _contains(value, ("2026", "官網", "官网", "目前", "現在", "现在", "current", "latest"))
        and _contains(value, ("資助", "资助", "支持", "funded", "supported"))
        and _contains(value, ("項目", "项目", "project"))
        and _contains(value, _AMOUNT)
    )
    if not (_contains(value, _STATS) or ("gcc" in value and _contains(value, _REGION + _CATEGORY)) or current_project_count):
        return None
    if not _contains(value, _AMOUNT + _REGION):
        return None
    if _contains(value, _REGION):
        return "regions"
    if _contains(value, _CATEGORY + ("里程碑完成", "milestone completion")):
        return "categories"
    if _contains(value, ("成本", "cost")):
        return "cost"
    if _contains(value, ("人次", "donor")):
        return "donors"
    if _contains(value, ("項目", "项目", "project")):
        return "projects"
    return "overview"


def load_approved_homepage() -> dict | None:
    """Read only the owner-reviewed static projection; no runtime web scraping."""
    try:
        data = yaml.safe_load(DATA_PATH.read_text(encoding="utf-8"))
        source = data["source"]
        review = data["review"]
        headline = data["headline"]
        categories = data["categories"]
        regions = data["regions"]
        if (
            data.get("schema_version") != "1.0"
            or source.get("url") != SOURCE_URL
            or source.get("site_update_year") != 2026
            or source.get("stated_period") is not None
            or not source.get("checked_at")
            or review.get("status") != "approved"
            or "bot_qa" not in review.get("allowed_uses", [])
            or not review.get("reviewed_at")
            or not review.get("reviewed_by_role")
            or not isinstance(categories, list) or len(categories) != 6
            or not isinstance(regions, list) or len(regions) != 5
            or not all(isinstance(row.get("id"), str) and isinstance(row.get("label"), str) and isinstance(row.get("amount_usd_k"), (int, float)) for row in categories + regions)
            or not all("milestone_completion_percent" in row for row in categories)
            or not all(k in headline for k in ("donation_amount_usd", "project_count", "direct_donation_and_matching", "donation_person_times", "operating_cost_ratio_percent"))
        ):
            return None
        return data
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError):
        return None


def select_donation_answer(question: str, lang: str) -> DonationAnswer:
    value = question.casefold()
    if (
        "2026" in value
        and _contains(value, ("2023", "2024", "2025", "報告", "报告"))
        and _contains(value, _STATS + _REGION)
    ):
        comparison = {
            "zh-TW": "2023–2025 歷史報告與 2026 年更新的官網捐贈展示分屬不同資料範圍；官網沒有標示統計截止日，不能直接計算增長或用地區金額相減。請分別查閱兩份來源：",
            "zh-CN": "2023–2025 历史报告与 2026 年更新的官网捐赠展示分属不同资料范围；官网没有标示统计截止日，不能直接计算增长或用地区金额相减。请分别查阅两份来源：",
            "en": "The 2023–2025 report and the website's 2026 donation display have different scopes. The site gives no statistics cutoff, so their figures cannot be used to calculate growth or regional differences directly. Check both sources:",
        }
        return DonationAnswer(True, f"{comparison.get(lang, comparison['zh-TW'])}\n{HISTORY_URL}\n{SOURCE_URL}{COMMUNITY_INVITE_FOOTER.get(lang, COMMUNITY_INVITE_FOOTER['zh-TW'])}")
    intent = _intent(question)
    if not intent:
        return DonationAnswer(False)
    data = load_approved_homepage()
    if data is None:
        unavailable = {
            "zh-TW": "官網捐贈數據暫時無法核對，請查看 GCC 官網：",
            "zh-CN": "官网捐赠数据暂时无法核对，请查看 GCC 官网：",
            "en": "The reviewed homepage donation figures are unavailable. Check the GCC website:",
        }
        return DonationAnswer(True, f"{unavailable.get(lang, unavailable['zh-TW'])}\n{SOURCE_URL}{COMMUNITY_INVITE_FOOTER.get(lang, COMMUNITY_INVITE_FOOTER['zh-TW'])}")
    h = data["headline"]
    if lang == "en":
        lead = "The 2026 update of the GCC website currently displays"
        boundary = "The site does not specify a statistics cutoff. These display figures are not proof of actual transfers, individual grant payments or current cumulative totals. The 2023–2025 report covers a different period."
        if intent == "regions":
            body = "regional map amounts: " + "; ".join(f"{_label(r, lang)} {r['amount_usd_k']}K USD" for r in data["regions"]) + ". Do not add these map figures and present the sum as the site's donation total."
        elif intent == "categories":
            body = "category amounts and displayed milestone completion rates: " + "; ".join(
                f"{_label(r, lang)} {r['amount_usd_k']}K USD" + (f", {r['milestone_completion_percent']}%" if r['milestone_completion_percent'] is not None else ", milestone rate not counted")
                for r in data["categories"]
            ) + ". The rates are site aggregates, not proof that a specific grant milestone was accepted."
        elif intent == "cost":
            body = f"an operating cost ratio of {h['operating_cost_ratio_percent']}%."
        elif intent == "donors":
            body = f"{h['donation_person_times']} donation instances. This is not a count of unique donors."
        elif intent == "projects":
            body = f"{h['project_count']} projects. This is a website display figure, not an audited count of disbursed projects."
        else:
            body = f"donation amount {h['donation_amount_usd']}; {h['project_count']} projects; {h['direct_donation_and_matching']} direct donations and matching; {h['donation_person_times']} donation instances; operating cost ratio {h['operating_cost_ratio_percent']}%."
        return DonationAnswer(True, f"{lead} {body}\n\n{boundary}\nSource (checked {data['source']['checked_at']}): {SOURCE_URL}{COMMUNITY_INVITE_FOOTER['en']}")
    simplified = lang == "zh-CN"
    lead = "GCC 2026 年更新的官网目前显示" if simplified else "GCC 2026 年更新的官網目前顯示"
    boundary = (
        "官网没有注明统计截止日期。这些是页面展示数据，不是具体项目实际拨款或里程碑验收的证明；2023–2025 历史报告属于另一时期。"
        if simplified else
        "官網沒有註明統計截止日期。這些是頁面展示數據，不是具體項目實際撥款或里程碑驗收的證明；2023–2025 歷史報告屬於另一時期。"
    )
    if intent == "regions":
        body = ("地区地图金额：" if simplified else "地區地圖金額：") + "；".join(f"{_label(r, lang)} {r['amount_usd_k']}K USD" for r in data["regions"]) + "。"
        body += "地图数字不能自行加总并当作官网捐赠总额。" if simplified else "地圖數字不能自行加總並當作官網捐贈總額。"
    elif intent == "categories":
        body = ("分类金额／页面里程碑完成率：" if simplified else "分類金額／頁面里程碑完成率：") + "；".join(
            f"{_label(r, lang)} {r['amount_usd_k']}K USD" + (f"／{r['milestone_completion_percent']}%" if r['milestone_completion_percent'] is not None else ("／未统计" if simplified else "／未統計"))
            for r in data["categories"]
        ) + "。"
    elif intent == "cost":
        body = f"运营成本比例 {h['operating_cost_ratio_percent']}%。" if simplified else f"營運成本比例 {h['operating_cost_ratio_percent']}%。"
    elif intent == "donors":
        body = f"捐赠人次 {h['donation_person_times']}；人次不等于独立捐赠人数。" if simplified else f"捐贈人次 {h['donation_person_times']}；人次不等於獨立捐贈人數。"
    elif intent == "projects":
        body = f"项目数量 {h['project_count']}；这是官网展示值，并非经核实的实际拨款项目数。" if simplified else f"項目數量 {h['project_count']}；這是官網展示值，並非經核實的實際撥款項目數。"
    else:
        body = (
            f"捐赠金额 {h['donation_amount_usd']}；项目数量 {h['project_count']}；"
            f"直接捐赠与配捐 {h['direct_donation_and_matching']}；捐赠人次 {h['donation_person_times']}；"
            f"运营成本比例 {h['operating_cost_ratio_percent']}%。"
            if simplified else
            f"捐贈金額 {h['donation_amount_usd']}；項目數量 {h['project_count']}；"
            f"直接捐贈與配捐 {h['direct_donation_and_matching']}；捐贈人次 {h['donation_person_times']}；"
            f"營運成本比例 {h['operating_cost_ratio_percent']}%。"
        )
    source_label = "来源" if simplified else "來源"
    return DonationAnswer(True, f"{lead}：{body}\n\n{boundary}\n{source_label}（{data['source']['checked_at']} 查核）：{SOURCE_URL}{COMMUNITY_INVITE_FOOTER.get(lang, COMMUNITY_INVITE_FOOTER['zh-TW'])}")
