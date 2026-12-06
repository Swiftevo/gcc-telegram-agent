# GCC QA Fact Boundaries

This runbook defines which funding-policy claims the bot may present as official,
how those claims are sourced, and how to update or roll back the deterministic
answers introduced by `QA-FACT-001`.

## Purpose

General Q&A must not convert an internal bot heuristic into GCC policy. Questions
about funding process, review criteria, scoring, timing, and governance execution
are high-risk because a plausible but unsupported answer can mislead applicants.
For these intents, the bot uses reviewed deterministic answers before considering
the language model.

## Reviewed public sources

### 2026 官網捐贈數據

GCC content owner 於 2026-12-04 指定[官網首頁](https://www.gccofficial.org/)
「捐贈數據」作 Bot 問答來源，並確認這是 2026 年更新，與
《2023–2025 公共物品之路》歷史報告按年份分開引用。官網沒有明列統計截止日；
Bot 只說「官網目前顯示」，附 2026-12-04 查核日期，不宣稱為截至今日的累計
實付、付款項目數或可追溯的會計報表。靜態核准投影存於
`data/gcc-donation-homepage.yaml`，runtime 不抓取網站，也不把整頁放進 AI prompt。

官網展示 `$1.15M+`、項目 `45+`、直接捐贈與配捐 `100+`、捐贈人次
`100+`、營運成本比例 `26%`；六個分類金額、頁面所列里程碑完成率及五個
地區地圖金額按原欄位保存。地圖五數相加為 1,039K USD，與分類總和及
`$1.15M+` 並非同一個可直接比較的總額；網站未交代差異口徑，Bot 不自行
求和或推斷原因。地圖與 2023–2025 報告的地區數字也不得合併成同一年。
分類「完成里程碑」比例不能用作單項 grant 驗收或撥款證據；
「捐贈人次」也不能稱為獨立捐贈人數。

問答採固定資料與明確來源，歷史年份／報告問題仍用已核准的報告；
跨 2023–2025 與 2026 的捐贈比較只提供兩份來源及不可直接計算增幅的界線，
個案、現行申請與收款地址安全路由維持優先。若核准檔失效或撤銷，
Bot 改回覆暫時無法核對與官網連結，不讓 AI 猜數字。合併後須在私訊及
指定群組 mention 驗證總額、分類、地區和歷史問題；若官網改版，先由
content owner 核對新數據並經 PR 更新。回退可撤銷投影核准或 revert 該 release。

Verified on 2026-09-12:

| Claim scope | Canonical source | Permitted statement |
|---|---|---|
| Overall funding process | <https://www.gccofficial.org/about> | Initial screening, full review, due diligence, voting-committee decision, then agreement and milestone/progress management; the page says decisions usually require at least two-thirds support |
| Public Fund | <https://www.gccofficial.org/application/public> | Published considerations, application forms, exclusions, and an 8–12 week round cycle |
| Special Funds | <https://www.gccofficial.org/application/special> | Theme-specific, small, rolling applications described as faster; use the listed fund-specific forms |

GCC content owner confirmed on 2026-10-22 that the public
[Cohort 4 announcement](https://x.com/GCCofCommons/status/2103414364414079142?s=20)
is approved and takes precedence over the website's older four priority
categories **for this round**. The owner supplied the announcement text and
source URL; the X post could not be independently fetched from this environment.
The [Public Fund page](https://www.gccofficial.org/application/public) and its
project form were checked separately. The form identifies Cohort 4; a separate
personal-basic-income form on that page contains older cohort wording and must
not be presented as the Cohort 4 application form.

The general public pages do not publish 40/30/20/10 weights or 70/40
thresholds. They do not specify a duration for every review stage; Cohort 4's
announcement adds planned dates for some stages. The bot must not infer
unpublished durations or turn planned dates into actual execution claims.

## University Builder plan 2026

On 2026-10-22, the GCC content owner approved the supplied public announcement
and 23-page appendix for Bot Q&A. The external application is
<https://survey.gccofficial.org/552158?lang=zh-Hans>; the owner-supplied
[appendix](https://docs.google.com/document/d/1kxkpeluBX7k4sAi_uV7aAO0TFOw8BTvSLmkd7XhEWiI/edit?usp=sharing)
contains category details. `data/university-builder-2026.yaml` is the small,
reviewed runtime projection; the whole PDF and its fast-changing Appendix B
topic list are not placed in the model prompt.

This is an independent 2026 university programme, not the historical 2025
university Web3 line, ETH City or Cohort 4 Public Fund. Its 30/25/20/15/10
review weights belong **only** to this plan. Announced grant caps, cadence and
milestone payment rules do not prove any award, accepted milestone or payment.
The external form handles applications and private executor identity; the Bot
must not solicit those details or show its legacy internal application button.

Two public-source discrepancies remain. The form currently says alumni linkage
is 200 USD/event, while the owner approved the appendix's **150 USD/event**.
The appendix says daily operations are applied for by semester, while the owner
approved the form's **annual application**. Bot answers use those owner-approved
values and explicitly flag the mismatches. GCC must synchronize the form and
appendix; until then, applicants should confirm the final amount with GCC.

The approved Chinese text is Simplified Chinese. Traditional Chinese and
English prompts receive an explicit language fallback, pending human-reviewed
translations. `gcc_agent.qa.university_builder` fails closed without approval
or source metadata and takes precedence over generic special-fund links only
for current university-plan questions. Historical and ETH City questions retain
their own routes. After merging, verify private/group answers and rollback by
reverting the release or disabling this reviewed projection if a material fact
is withdrawn.

## Required distinctions

- The official website describes GCC's public process and considerations.
- The Bot no longer collects or scores applications. Historical in-Bot scores
  are not official GCC scores, must not enter general Q&A, and cannot establish
  approval or rejection. Applications go through official external forms.
- A community-call invitation is an optional next step, not a numbered review
  stage.
- A signed Snapshot proposal or vote records a governance proposal or decision.
  It does not by itself prove actual disbursement, milestone acceptance, or an
  unlock. Unreconciled execution claims remain unknown and are handled under
  `GRANT-RECON-001`.
- Public Fund details must not automatically be generalized to every Special
  Fund.
- Cohort 4's OPS focus, five unweighted criteria and 2026-09-25 through
  2026-10-31 23:59 (UTC+8) application window are round-scoped facts from the
  approved announcement, not permanent GCC policy. Its November/December
  screening, Demo Day, results and M0 dates are **plans**, not proof of events,
  grant agreements or payment. After the deadline, the bot must not claim the
  round is still accepting applications without a fresh owner-approved update.
- The announcement's 50+ projects, 100+ builders and >USD 1.6m cumulative
  donation claim has a different period/scope from the 2023–2025 report's
  aggregates. Do not use it to answer a current historical-total question
  until the accounting scope is reconciled. Cohort 3's ~USD 260,000 is
  described as *planned* support, not disbursement.
- `projects.yaml` contains 63 legacy catalogue records. This is not a verified
  count of funded projects and must not enter the AI prompt as such. For an
  overall project-count question, the approved report provides only **45+
  supported projects during its historical period**. The actual paid-project
  count and present-day cumulative count remain unverified.

## Runtime behavior

`gcc_agent.qa.facts` handles reviewed policy intents in Traditional Chinese,
Simplified Chinese, and English. It covers:

- funding and review process;
- review criteria;
- whether an official numeric score exists;
- published timing and unknown per-stage timing;
- direct or contextual requests for sources;
- Snapshot decision versus actual execution.

These answers include direct sources and bypass the language model. Other
questions may use the model, but its system prompt excludes the internal rubric
and instructs it to identify unpublished information rather than guess.

`gcc_agent.qa.cohort4` loads the approved, public, round-scoped facts from
`data/cohort4.yaml` and answers explicit Cohort 4/current OPS intents before
the older general facts. It fails closed if approval/source metadata is missing.
The approved text is Simplified Chinese; Traditional Chinese and English
queries receive an explicitly labelled language fallback pending human-reviewed
translations. General historical projections retain their historical scope.

## Updating the facts

1. Re-read all three canonical pages and record the review date.
2. Update the localized answer in `gcc_agent/qa/facts.py` and the concise fallback
   policy in `values.yaml` together.
3. Preserve the distinction between Public and Special Funds.
4. Add or update exact Traditional Chinese, Simplified Chinese, and English
   regression cases.
5. Run `python -m tests` before opening a pull request.
6. After deployment, test the process, source, score, timing, and Snapshot prompts
   through an allowed Telegram path without submitting personal data.

For Cohort 4 updates, confirm with the content owner, update `data/cohort4.yaml`
and `values.yaml` together, preserve the time and planned-versus-actual boundaries,
then test private and group replies in addition to the automated suite. A website
copy change alone does not override the reviewed round-specific record.

## Rollback

If a published fact is found to be wrong, revert the affected release or replace
that deterministic answer with a source-only response stating that the detail is
under review. Do not restore the old numeric rubric to the general Q&A prompt.
If the website is temporarily unavailable, keep the last reviewed wording with
its direct URL and avoid adding new claims until a human content owner verifies
them.
