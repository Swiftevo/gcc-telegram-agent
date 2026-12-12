# GCC Telegram Agent Prioritized TODO

這是整個專案唯一的排序工作佇列。完整審視依據見
[`docs/project-log.md`](project-log.md)。內容證據的細項只在
[`docs/project-evidence-todo.md`](project-evidence-todo.md) 展開。

## 執行規則

1. 同一時間只處理一個最前面的未完成項目；不得因較容易而跳級。
2. P0 未清完前，不主動擴大 production 用戶或收集更多個人／申請資料。
3. 程式／設定工作完成須有測試、production 驗證、文件及 rollback 說明；純政策決定以 owner 核准文件及明確的後續實作任務作出口，不宣稱已部署。
4. 若項目需要產品或治理決定，先記錄決定與責任人，再寫程式。
5. 完成後將項目移到「Done」，並在 project log 加日期、PR、驗證證據和殘餘風險。
6. 現階段凍結新功能；先修復已承諾但不可靠、不完整或可能誤導的現有功能。資料庫擴充、
   semantic search 和新指標不得越過 P1 修復項目。
7. GCC content owner 已批准的限時公開公告可作現行事實糾錯；仍須經完整測試、merge
   和 production E2E，不能藉此擴大 Bot 功能或繞過其他資料治理任務。

優先級定義：

- **P0 Critical**：已存在的安全、資料保存或核心 production 閉環風險。
- **P1 High**：影響可靠性、申請處理、公平性或持續交付。
- **P2 Medium**：提升產品價值及 public-goods 資料可重用性。
- **P3 Later**：規模化、便利性或非阻塞改善。

## 資助資料衝突隔離規則

- Snapshot／投票簽署只證明當時的提案、治理授權或決定，不自動證明實際撥款、
  milestone 驗收或解鎖金額。
- 實際執行必須由交易、會計、付款、驗收紀錄或獲授權跟進人確認；各者要分開記錄，
  不得以 snapshot 欄位互相代替。
- 尚在專人核對的衝突保留所有來源及差異，標成 `unknown`／`pending_reconciliation`；
  bot 不得把它說成已核實事實，AI review／分數亦不得使用該爭議 claim。
- 衝突核對列入 `GRANT-RECON-001`，但不阻塞測試、QA 正確性、申請持久化、私隱、
  維運及其他非衝突案例資料的修復。

## Next up：嚴格執行順序

原本單一 `PRIV-001` 已於 2026-09-13 拆成 `PRIV-001A` 至 `PRIV-001H`；A–F、H 已完成。
`ACCESS-001` 已收起 email verification；`GROUP-ACCESS-002` 亦已讓指定群組現任成員
使用私人一般問答並完成 production 驗收。GCC owner 於 2026-12-07 決定將 `PRIV-001G`
降至 P2、排在 P1 工作之後：30／90 日 live SQLite 定期清理已運作，主動查閱／匯出／刪除
流程仍待 `ACCESS-002`；GCC owner 於 2026-12-08 將 `ACCESS-002` 亦後移至 P2。
`PRIV-001G` 仍為 P2；15 筆舊 Fly 個人 token 的逐筆用途核對另列 `FLY-TOKEN-001`，不阻塞已完成的 `PRIV-001H` MVP 存取與副本清冊。

2026-12-07 流程圖盤點的管理員命令斷點 `ADMIN-CMD-001` 及群組配額斷點
`QA-LIMIT-001` 已完成；其餘問答斷點由 `QA-CLARIFY-001` 承接；`projects.yaml` 的 runtime 文件矛盾由 `DOC-RUNTIME-001`
承接。已核准 onboarding 尚未接線、其餘五筆案例尚未審核，分別沿用
`ONBOARDING-RUNTIME-001`、`PGDATA-001`，不另開重複待辦。外部表格沒有結果回寫
Bot、email verification 暫停是現行產品界線，不列為故障。
`COHORT4-FACT-001` 的截止後私訊／指定群組問答已由 owner 驗收，移至 Done；
`COHORT4-WEB-001` 由網站內容負責人稍後處理，不阻塞 Bot 問答驗收。
2026-12-10，GCC owner 決定暫緩 `REPO-HISTORY-001` 的公開 fork／舊錄影後續處理，
先繼續主版本工作；已確認的範圍與未知事項記於本機 Git-ignored 私有審計。
此決定不代表舊存取資料已失效或 Git 歷史已清除。
`REPO-GOV-001` 的指南、入口檔、PR 模板及敏感路徑 CODEOWNERS 已隨 PR #102 合併，
main 部署成功。2026-12-10 GCC owner 明確選擇維持 0 人強制批准；CODEOWNERS
只請求審核，不構成合併門檻。owner 將 backup operator 的指定與隔離演練
併入 `RELEASE-DRILL-001`，`REPO-GOV-001` 依 MVP 範圍移至 Done。
準備隔離演練時發現 Dockerfile 的 `COPY . .` 可在本機建置時帶入未被
`.dockerignore` 排除的私有目錄及 Git 歷史；`IMAGE-CONTEXT-001` 已經
隔離建置檢查、main 部署與健康端點驗收。`RELEASE-DRILL-001` 的指定後備操作員
已在隔離環境手動完成映像回退及恢復演練，依社區 Bot MVP 範圍移至 Done。

| 次序 | ID | 優先級 | 工作 | 完成定義／出口條件 | 依賴 |
|---:|---|---|---|---|---|
| 12a | ACCESS-002 | P2 | **人工管理身份的後續撤銷／降級政策** | 指定群組現任成員的私訊資格每次即時查核；退群後下次查核即失去一般問答資格，普通閒置身份已有 90 日清理。`/block`、`/unblock`、operator audit 與即時撤銷測試已由 `ACCESS-PAY-001` 完成。剩餘：對人工授予的特殊身份及封鎖紀錄，定義何時降級、撤銷或保留，以及由誰執行和核對；不重啟 email verification | TEST-001；ACCESS-001；PRIV-001D；ACCESS-PAY-001 |
| 12b | FLY-TOKEN-001 | P2 | **逐筆核對 15 筆舊 Fly 個人 token** | 依本機私有 access register 的建立時間及來源，確認每筆實際用途、持有人及是否仍需保留；GCC owner 已批准暫時保留，不能憑日期猜測後直接撤銷。確認不再需要的 token 再分批撤銷並驗證 Fly CLI、Dashboard、Grafana 與 GitHub 部署；只在私有名冊記錄個別結果，公開日誌只寫總量與日期 | PRIV-001H；PRODUCTION_ACCESS_OPERATOR |
| 13 | PRIV-001G | P2 | **提供用戶資料查閱、匯出及刪除流程** | 驗證 requestor，只處理自己的資料；完整涵蓋重複儲存及關聯 row，記錄最小 audit，清楚說明 backup／Telegram 外部副本延遲 | PRIV-001C、PRIV-001D、PRIV-001F；ACCESS-002；PRIV-001H 副本邊界 |
| 14 | ONBOARDING-RUNTIME-001 | P2 | **把核准的新手內容接入輕量、問題驅動問答** | 僅讓 `GCC_GROUP_ID` 現任 human 成員使用；以 `data/onboarding.yaml` approved topics 作 deterministic-first 回答，每次最多一個自然延伸提示、不建立按鈕選單；不自動抓飛書、不新增永久興趣 profile、不改申請／管理能力；以已核准 Cohort 4 OPS 方向為現行優先內容；完整 private／group、rate-limit、session、fallback、fact-boundary、production E2E 及 rollback 驗收 | `ONBOARDING-CONTENT-001` baseline；Cohort 4 owner priority 已定；P1 scope freeze；多語另見 `ONBOARDING-I18N-001` |
| 14a | COHORT4-WEB-001 | P2 | **對齊官網仍顯示的舊四類及表格入口** | 由網站內容 owner 稍後確認公共基金頁、Cohort 4 項目表格、任何舊個人基本收入表格及公告之間的方向、日期和入口；更新公開網站或清楚標示舊輪次，避免 Bot 與網站互相矛盾；不由 Bot 自動改網站 | GCC 網站內容 owner；COHORT4-FACT-001 已完成 |
| 14b | UNIVERSITY-2026-SOURCE-001 | P2 | **同步高校計劃表格、附錄及官網入口** | 外部表格的校友聯動改為 owner 核准的 150 USD／場；附錄日常運營改為按年度申請；官網舊高校 Web3／通用專項入口標清 2025 歷史與 2026 新計劃，ETH City 仍為獨立線；變更後重驗公開頁及 Bot 路由 | GCC 表格／網站 owner；UNIVERSITY-2026-FACT-001 |
| 14c | QA-CLARIFY-001 | P2 | **讓含糊的跨計劃追問走出重複澄清** | 連續含糊追問時提供可直接選擇的具體計劃／年份及提問示例；用戶補足資訊後能轉入相應已審核來源，已核准的兩計劃比較仍可直接回答；未釐清時不落入無來源 AI 猜答；覆蓋私訊／群組、繁／簡／英及連續追問測試 | `gcc_agent/qa/prompts.py` 澄清路由；QA-ROUTE-001、QA-ROUTE-002 |
| 14d | DOC-RUNTIME-001 | P2 | **對齊舊項目表與實際問答資料接線文件** | 核實 production 問答沒有呼叫 `load_projects()` 後，修正 `docs/project-data-pipeline.md` 將 `projects.yaml` 稱為 runtime 相容來源的說法；明確標示它是凍結 legacy 清冊，列出現時 Bot 可用的 canonical case／歷史／當期資料入口，避免維護者把新資料寫入不被讀取的檔案；核對相關 README／資料指南的引用 | PGDATA-002、PGDATA-001；`gcc_agent/knowledge/loaders.py` 與 QA 呼叫鏈 |
| 15 | PGDATA-001 | P2 | **讓非衝突、已審核的 public-goods cases 成為 QA 資料來源** | Schema 0.4、migration／inventory、來源私隱邊界及 deny-by-default QA gate 已完成。OSKey 四份來源及私訊／群組總覽、撥款、訪談進度真實問答均已驗收；USD 是其公開計價單位，實際撥付資料不公開。OpenRPC 三份來源及私訊／群組歷史問答已驗收；金額維持 USDC，實際交付與撥付未知。2025 ETH City／高校 Web3 兩條獨立資助線各 30,000 USD 為 owner 確認的治理核准額度，私訊／群組問答已驗收；只用於歷史問答，不代表個別獲批或撥款。剩餘：逐案審核其他 5 筆案例，申請評審仍封閉。評分另由 REVIEW-001 控制 | QA-FACT-001、PRIV-001A／PRIV-001H；PGDATA-002 |
| 16 | REPORT-KB-RUNTIME-001 | P2 | **把已批准的歷史 projection 接入 Bot 問答** | 原本七個 `approved_projections` 已接入，完整 extract 不入 prompt；第八個報告期支持項目短答已隨 `QA-COUNT-001` merge 並完成私訊／群組 E2E。deterministic link-first 回覆附公開報告 citation，現行政策／申請問題繼續由 current routes 處理；Builder flight 回答 297 申請、132 人次及報告所列 50.4%，並註明 50.4% 分母／算法未交代；已有兩年 aggregates、programme reach、private／group、locale fallback、fact-boundary、prompt-isolation 及 rollback 測試 | REPORT-KB-001B；P1 scope freeze；現行政策問答繼續由 QA-FACT-001 優先 |
| 17 | CONTENT-001 | P2 | **修正非衝突 seed case 的證據與私隱缺口** | 完成 evidence 子清單可獨立核實的 Tier A 項目；每個公開 claim 有來源或明確 unknown；由內容 owner review；撥款／milestone 衝突移交 `GRANT-RECON-001`，不得猜測或阻塞其他 case | PGDATA-001 可平行設計，發佈受 PRIV-001H 約束 |
| 18 | GRANT-RECON-001 | P2 | **由專人核對治理決定、實際撥款及 milestone 解鎖差異** | 對每個爭議 case 分開記錄 snapshot decision、實際 disbursement、milestone acceptance／unlock；保留衝突來源；由獲授權 owner 確認後才解除 `pending_reconciliation`；未確認資料不進 bot 事實回答或 review | GCC 指定跟進人及會計／交易／驗收證據；不阻塞其他修復 |
| 19 | GOVERNANCE-001 | P2 | **確定 public-goods database 的授權與貢獻治理** | 決定資料 license（不只程式 MIT）；定義 provenance、版本、更正、撤回、敏感資料及 reviewer policy；提供 public contribution template | PRIV-001A、PRIV-001H |
| 20 | PRODUCT-001 | P2 | **建立產品成效指標與回饋迴路** | 指標能區分 onboarding、問答資格、link-first、AI 及官方申請連結引導；Bot 不再計算 started/submitted/followed-up，外部表格成效須另經資料治理確認；不以收集更多 PII 為代價 | Scope freeze；APP-001、PRIV-001C／PRIV-001H |
| 21 | I18N-001 | P3 | **避免問答正文與固定尾句混用不同語言** | OSKey 首筆 fixed reply 已加入繁／簡／英對應文案並隱藏內部狀態碼；全局仍有英文問題正文配中文例會提醒等語言落差。後續決定以 Telegram locale、問題語言或答案語言為準並統一整則回覆；繁／簡／英的 link-first、AI、private、group 路徑有測試；不改事實內容或存取規則 | 2026-09-15 `GROUP-ACCESS-002` production 群組 E2E 與 OSKey 首案檢查發現；非阻塞 |
| 22 | ONBOARDING-I18N-001 | P3 | **為新手 onboarding 內容建立多語審核與 fallback** | 以 `data/onboarding.yaml` 的 GCC owner 核准簡中 baseline 為來源，分別建立繁中／英文版本及 locale-specific `draft`／`published` 狀態；每個版本經人工核對後才發佈，未翻譯內容不得由 AI 臨時翻譯後冒充官方文字；定義缺少語言時的安全 fallback；內部、持續修改的飛書文件不直接成為 runtime 依賴，亦不把其 URL 寫入公開 production content | GCC owner 稍後提供翻譯／review 時間；內容 baseline 不代表已接入 runtime；非阻塞 |
| 23 | CONTENT-002 | P3 | **擴充案例覆蓋與 outcome evidence** | 完成 evidence 子清單 Tier B/C；按類別逐批 import、review、release；不以「63 個全部匯入」取代品質門檻 | Scope freeze；CONTENT-001、GOVERNANCE-001 |
| 24 | SEARCH-001 | P3 | **在 schema 穩定後評估 semantic search** | 先用 deterministic retrieval 建 baseline；量度準確率、引用率、成本及隱私；只有明顯優於 baseline 才引入 embeddings/vector store | Scope freeze；PGDATA-001、代表性 eval set |

## Owner 暫緩（不阻塞主版本）

| ID | 原優先級 | 狀態與重新啟動條件 |
|---|---|---|
| REPO-HISTORY-001 | P1 | 2026-12-10 owner 決定暫緩；主儲存庫已清理的舊資料仍可見於 Git 歷史，公開 fork 的現行版本亦待協調。錄影來源存取是否仍有效未知；待 owner 願意安排來源核實及 fork 協作時重新啟動。重寫歷史需另作決定，未獲批准。私有審計留在本機 Git-ignored 位置，不公開存取值。 |

## Done

以下較早完成項目所寫的 `PRIV-001E` 後續安排，以本日的零資料核對與關閉決定為準。

| 日期 | ID | 原優先級 | 完成內容 | 證據 |
|---|---|---|---|---|
| 2026-12-12 | RELEASE-DRILL-001 | P2 | 指定後備操作員以自己帳號手動執行隔離映像切換；current → known-good → current 共用一次性 SQLite，三段均完成 schema 6／quick check `ok`、三個健康端點 200、映像與提交可追溯。GCC owner 接受工作流程的自動核對作為社區 Bot MVP 的操作員驗收；無額外 Fly／正式資料權限。未演練正式 Fly 回退、Telegram 真實回覆或未來 schema 變更 | PR #106／merge `62ee467`；main [Verify release／Deploy app run 48813776610](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48813776610) 成功；指定操作員手動 [隔離演練 run 48953350804](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48953350804) 成功，三段耗時 13／11／12 秒（含容器停止）；2026-12-12 production `/healthz`、`/readyz`、`/opsz` 均 200；操作員與映像詳情記於本機 Git-ignored 私有名冊 |
| 2026-12-11 | IMAGE-CONTEXT-001 | P1 | `.dockerignore` 排除 Git 歷史、本機私有目錄、備份、環境檔及 SQLite 暫存檔；隔離 Docker 建置檢查以無敏感資料的 sentinel 驗證映像保留 `main.py`、不含排除路徑。已在 main 部署並通過健康端點。回退須使用已核實且沒有相關路徑的映像重新建置；不得撤銷排除規則作為回退。舊映像及公開 Git 歷史不在本次修補範圍 | PR #104／merge `a590667`；PR Actions `48565368461` 的 `Exclude local private files`、`48565367671` 的 `Verify release` 通過；main Actions `48659571744` 的 `Verify release`／`Deploy app` 通過；2026-12-11 唯讀檢查 `/healthz`、`/readyz`、`/opsz` 均為 HTTP 200。沒有檢查或輸出任何私有檔內容 |
| 2026-12-10 | REPO-GOV-001 | P2 | 採 main-only PR／Verify release 流程；建立單一 Agent 指南、薄入口、PR 模板、敏感路徑 CODEOWNERS 及緊急修復程序。owner 決定社區 Bot MVP 維持 0 人強制批准；CODEOWNERS 只請求審核。三位 write 協作者維持共同部署權限；後備操作員的指定／訓練轉入 `RELEASE-DRILL-001` | PR #102／merge `3ffc882`，main Actions run `48546966397` 成功；GitHub CODEOWNERS parser 0 錯誤；2026-12-10 ruleset 唯讀核對仍為 0 required approval、code-owner review disabled、PR／Verify release／thread resolution 生效；owner 文字決定 MVP 審核及後備訓練安排。未改平台權限或 production 資料 |
| 2026-12-10 | QA-LIMIT-001 | P1 | 群組空 `@Bot` 訊息先做封鎖檢查並提示補問題、不扣配額；被忽略的群組命令無回覆且不扣配額；真正問題仍走原有封鎖與每日 20 條限額。私訊限額未改，沒有資料庫遷移 | PR #100／merge `d38e472`；本機完整 33 個測試檔與 main [Actions run 48408637522](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48408637522) 通過；計數測試斷言空提問／命令零扣額、正常問題扣一次；owner 確認群組空提問有提示、`/status` 無回覆、正常問題有回答；部署後 `/readyz`、`/opsz` 均 200。沒有讀取 production 個人計數或上傳截圖 |
| 2026-12-10 | COHORT4-FACT-001 | P1 | 已核准 Cohort 4 公告的 OPS 三方向、申請截止、選拔因素、計劃時間表及推薦條件已接入 Bot；截止後回覆申請期已過，不把計劃節點當作結果或撥款。官網舊四類及開放字句由網站 owner 稍後處理，仍列 `COHORT4-WEB-001` | PR #51／merge `40fd644`；`tests/qa/test_cohort4.py` 涵蓋到期、來源與事實邊界；2026-12-10 owner 確認私訊與指定群組詢問「Cohort 4 還能申請嗎？」均回答已截止、沒有聲稱仍開放；本次未修改 Bot runtime |
| 2026-12-10 | RELEASE-001 | P1 | 五個 GitHub workflow 的外部 Action 均固定至已核實的完整 SHA；Fly setup Action 移除 `@master`，PR 與部署均固定 `flyctl 0.5.14` 並檢查版本；兩個 job 驗證 checkout 等於 `GITHUB_SHA`。更新與 rollback 流程見 operations runbook；實際 image rollback 演練仍是 `RELEASE-DRILL-001` | PR #97／merge `ccd3ee2`；main [Actions run 48397359353](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48397359353) 的完整 Verify release 與 Deploy app 成功；Fly `image show --json` 唯讀查得 Machine `7813de2bdd3638` 的 `GH_SHA=ccd3ee2971952750f8e94b7d340926d277e543e6` 與 main commit 相符、digest `sha256:e333bfda9f876df652cca8f6e4d0ed4517462a1e9a37afb1e9bc019b24b66398`；`/healthz`、`/readyz`、`/opsz` 均 200。未改 SQLite、token 或 volume |
| 2026-12-09 | PRIV-001H | P1 | 完成社區 Bot MVP 的 production 存取與副本邊界：指定可換人的直接操作角色、三名共同部署人員與 Fly Team 權限；新 app deploy token 已經 CI／Bot 驗收。Fly CLI 查得每日快照啟用、現行及逐筆保留 14 日，14 筆均 `created`，既有隔離還原演練已通過；控制台仍顯示 5 日，還原前須重查。Fly `/data`、本機常用目錄及已連接 Drive 搜尋未見手動副本，其他位置保持未知；owner 在一對一管理員聊天搜尋未見舊申請通知。本機私有 access register 已建立並由 Git 忽略。owner 決定暫不新增離站備份，15 筆舊 token 暫保留並轉 `FLY-TOKEN-001` 逐筆核對 | PR #95 已 merge；本後續 PR 補齊 CLI／清冊證據。`git check-ignore` 確認私有名冊不入 Git；沒有讀 token 值、資料庫 row 或聊天內容，亦沒有撤銷 token／更動 production 設定；未覆蓋的舊副本與個人 token 權限列為已知殘餘風險 |
| 2026-12-07 | ADMIN-CMD-001 | P1 | `/status`、`/update_values` 改由獨立私訊管理權限檢查處理，不再查群組資格或消耗每日問答配額；封鎖帳號仍拒絕。新增可選的 `ADMIN_COMMAND_USER_IDS` 設定，額外管理員只獲這兩個命令，不取得身份／封鎖操作權；正式環境沒有新增管理員 ID | PR #85／merge `fbcb62f`；本地及 main 完整 32 個測試檔、Actions `47717999272` Verify release／Fly Deploy 成功；GCC owner 真實私訊確認原管理員 `/status`、`/update_values` 正常，普通測試帳號 `/status` 被拒；驗收後 `/healthz`、`/readyz`、`/opsz` 均 200。新增／移除管理員與配額已滿由自動測試覆蓋，沒有在正式環境增列管理員或耗盡配額 |
| 2026-12-04 | DONATION-DATA-001 | P1 | 接入 2026 官網捐贈展示數據，與 2023–2025 報告分開引用；總額、分類、地區及付款證據界線由固定答案控制。分類及群組當前資料路由有自動測試；真實私訊總額／地區／歷史與群組歷史 mention 均通過 | PR #80／merge `28a41db`；main Actions `47163084306` 測試及 Fly deploy 成功；三個健康端點 200；owner 真實 Telegram 文字驗收見 project log，未上傳截圖 |
| 2026-12-03 | QA-COUNT-001 | P1 | 移除舊清冊 63 筆對 AI 的已資助總數暗示；通用總數問題只引用已審核歷史報告的報告期「支持項目 45+」，明言現時累計與實際撥款項目數未核實 | PR #77／merge `d834a41`；main Actions `47121989670` 完整測試及 Fly deploy 成功，三個公開健康端點 200；owner 真實私訊與指定群組 mention 同題均回覆歷史 45+、附來源及未知界線，沒有「63 個」；文字記錄見 project log，不上傳截圖 |
| 2026-11-24 | PRIV-001F | P1 | 啟用 30 日一般問答及 90 日合資格閒置身份的 live SQLite 定期清理；停用 email、已撤銷 credential 和例外跳過沿用安全規則；不處理備份／Telegram 等外部副本 | PR #73／merge `3ff6f32`；Fly v105、啟用前唯讀預覽、14 日 on-demand snapshot、`apply` 首次清理 33 session／108 message；清理後候選 0、`quick_check=ok`、外鍵問題 0、健康端點正常；owner 2026-11-24 真實私訊與指定群組明確 mention 問答均有正常回覆；文字驗收紀錄見 PR #74，不上傳截圖或對話內容 |
| 2026-11-23 | PRIV-001E | P1 | 關閉舊 Bot 內申請資料專項：現時 live SQLite 無舊申請草稿、提交或評分標記，不建立專用清理流程；外部備份與管理員 Telegram 副本的範圍仍由 `PRIV-001H` 核對 | owner 確認 Bot 不開放申請渠道並同意關閉此待辦；Fly production 唯讀 aggregate：42 筆 session、舊申請模式 0、含申請內容 draft 0、提交標記 0、評分標記 0、無效 JSON 0；沒有讀取申請內容或身份；`PRIV-001F` 不再依賴本項 |
| 2026-11-23 | PRIV-001D | P1 | 社區 Bot MVP 身份政策：一般 human／regular 閒置 90 日後可清理；封鎖及人工管理身份不自動刪除；群組資格僅為最近一次查核狀態；已停用 email challenge／地址資料列入安全清理，既有 agent credential 先人工核對撤銷 | 本 PR 的 `docs/privacy-data-map.md` 記錄界線，GCC owner merge 才批准 90 日與 email 清理政策；文件決定不代表 production 已刪除，實作／驗收交 `PRIV-001F`；舊申請與 audit／備份分別交 `PRIV-001E`／`PRIV-001H` |
| 2026-11-23 | PRIV-001C | P1 | 以社區問答 MVP 訂定私訊／群組、固定答案／AI 共用的 30 日 live 問答保存目標；現有兩份文字一起到期清理，保持 30 分鐘 session 與最多 20 條模型上下文；不新增分析或用戶興趣 profile；舊申請資料另由 `PRIV-001E` 處理 | GCC owner 指示採可實行的普通社區 Bot 標準；`docs/privacy-data-map.md` 記錄具體政策並以本 PR merge 批准 30 日；本 PR 只改文件，production 尚無自動清理，實作／驗收交 `PRIV-001F` |
| 2026-11-22 | ACCESS-PAY-001 | P0 | 指定 operator 才可變更身份、封鎖及解封；撤權同時作用於私訊及群組；收款地址問法回覆固定安全提示，AI 輸出地址亦受攔截；operator 操作有最小 SQLite audit | PR #65／#66 已 merge；owner 真實測試非 operator 拒絕、封鎖／解封及私訊／群組錢包問答；封鎖期間群組 mention 無回覆、解封後問答恢復；2026-11-22 Fly production 唯讀查得 grant unchanged、block／unblock changed 三筆 audit；未上傳截圖或記錄帳號 ID |
| 2026-11-17 | REVIEW-001 | P1 | 移除 Bot 內百分制、70／40 建議及申請通知；歷史分數只供舊 SQLite row 兼容，不能用作正式評分或新 QA；`/status` 不再列新申請 | PR #67／merge `5b92f43`；main Actions `44088712636` 完整測試／部署及 Fly Machine health 成功；公開三項健康端點 200；owner 真實私訊／群聊回覆均說明不評分，管理員 `/status` 截圖無新申請計數；未直接查看 production 舊資料 |
| 2026-11-17 | APP-001 | P2 | 正式申請只導向官網外部表格；停止 Bot 四步收集、提交成功暗示及管理員通知；舊 draft 在下次互動時隔離並保留原始資料，後續保存／刪除交 `PRIV-001E` | PR #67／merge `5b92f43`；owner 真實私訊通用／公共基金、群聊專項基金入口及 `/status` 驗收；舊 Telegram 按鈕找不到，callback 與 draft 隔離以自動測試覆蓋，沒有聲稱 production 舊按鈕 E2E |
| 2026-10-25 | QA-ROUTE-002 | P1 | 直接比較 2025 高校 Web3 與 2026 高校 Builder，或緊接澄清追問「兩者」，均只組合兩份核准資料；分清計劃池、單項上限、申請節奏及付款界線，無可比評審權重時不判斷難易；來源失效及未辨認追問不落回無來源 AI | PR #63／merge `53fef76`；完整 26 測試檔及 main Fly Deploy `40134430123` 通過；owner 05:31 私訊澄清後追問、05:38 指定群組直接比較均附三份來源且無舊錯答；之後 `/readyz`、`/opsz` 200、無 recent incident |
| 2026-10-25 | QA-ROUTE-001 | P1 | QA 先比較已審核案例、歷史報告、現行計劃、通用規則及項目連結的候選來源；具名案例不再被通用「2025＋治理」報告規則蓋過，報告獨有覆蓋數據仍走報告；跨計劃含混題先澄清；未審核資料保持關閉 | PR #61／merge `93da9ae`；本機與 main 完整 26 測試檔、Actions `40131131957` 驗證及部署通過；owner 真實私訊、群組、歷史報告及跨計劃四項問答通過；測試後 `/readyz`、`/opsz` 200，無 recent incident |
| 2026-10-22 | UNIVERSITY-2026-FACT-001 | P1 | 接入已核准的高校 Builder 2026 獨立問答、六類上限／申請節奏／本計劃專用權重及外部表格；首次私訊揭露 legacy Markdown 對附錄 URL `_` 的解析回歸，改為純文字發送後完成真實私訊及指定群組 mention 驗收；外部表格／附錄差異留給 `UNIVERSITY-2026-SOURCE-001` | PR #52／merge `d01490f`；PR #53／merge `efcdb07`；兩次完整 24 測試檔、Actions `39764528579` 驗證及部署成功；owner 香港時間 18:43 私訊及 18:44 群組截圖均有完整回覆，之後 `/readyz`、`/opsz` 200、`recent_incident: false` |
| 2026-10-20 | REPORT-KB-001B | P2 | GCC content owner 確認報告摘錄為已核實的歷史資料，並決定 Builder flight 採用 132 人次、122 為正文 typo；50.4% 因欠分母定義繼續 pending reconciliation；來源升為 human-reviewed／approved，建立五個有固定歷史邊界、section references、citation、excluded claims 及 review metadata 的 approved projections；runtime 仍未接入 | history schema 0.2、projection cross-reference／excluded-section／citation／historical-boundary／50.4% gates；compile、兩個 validators、14 項 focused tests 及完整 21 個測試檔通過；未改 Bot runtime、prompt、onboarding、cases 或 production 回覆 |
| 2026-10-20 | REPORT-KB-001A | P2 | 把公開的 GCC 2023–2025 報告建立成獨立、time-bounded 的組織歷史證據層；保存公開 Drive identity、原 PDF digest、頁碼分類和經清理摘錄；歷史數字不作現行政策、付款或 milestone 證據，122／132 衝突標成 pending reconciliation；個人證言、捐助人名單、QR 和逐項未核實 claim 不進 Bot；整層維持 pending／evidence_only／runtime disconnected | `data/gcc-public-history.yaml`、`docs/gcc-public-history.md`、history schema／validator／7 項錯誤注入 tests、CI gate；compile、兩個 validators 及完整 21 個測試檔通過；未改 Bot runtime、`values.yaml`、onboarding 或 canonical cases |
| 2026-09-25 | PGDATA-002 | P1 | 收斂 canonical case database、legacy migration、可重用來源清理及審核閘門；8 筆 cases 全部升至 schema 0.2.1，63 筆 legacy records 中 8 筆已映射、55 筆 `legacy_only`；所有來源維持 `pending`／`evidence_only`，沒有接入 Bot runtime | PR #41／merge `ccc22dd`；case validator、26 項 knowledge tests 及完整 19 個測試檔通過；production runtime 保持使用 frozen `projects.yaml`，後續由 PGDATA-001 處理 |
| 2026-09-15 | GROUP-ACCESS-002 | P1 | 指定 `GCC_GROUP_ID` 的現任 human `member`／`administrator`／`creator` 可使用私人一般問答；每次 live membership 查核、不升級帳戶；離群、blocked、Agent 或 API error fail closed；沿用每日限額及 private／group session 隔離；不開 Bot 內申請流程或新增管理能力；`/whoami` 反映有效資格 | PR #33／merge `7df1325`／Actions `34895178387` 完整測試及部署成功／production v65；owner 真實私訊 `/whoami` 得 `qa: yes`、一般及資助 link-first 問答正常且無申請按鈕；群組英文 explicit mention 正常；互動後 `/readyz`、`/opsz` 200、webhook pending 0、無 recent incident；英文正文配中文例會提醒另列 `I18N-001` |
| 2026-09-14 | ACCESS-001 | P1 | 正式收起 email verification：公開 onboarding／README／設定範例停止引導；legacy `/email`／`/verify` 只作三語 non-persisting 暫停回應；`/whoami` 隱藏 email；schema、dormant implementation 及 legacy data 保留待私隱政策；群組 mention-only QA 不變 | PR #31／merge `5f0ae98`／Actions `34787021266`／production v63；真實 `/start`、`/email`、`/verify` 通過；真實 `/whoami` 揭露 Markdown regression 後由 PR #32／merge `efe2ddb`／Actions `34790480003` 修復至 v64並通過；production aggregate 前後同為 users 2、verified 0、pending challenge 0、verified private message／draft 0；四項 readiness passing；容器 routing tests 通過；container 欠 `GH_SHA` 留待 RELEASE-001 |
| 2026-09-14 | PRIV-001B | P1 | 提供繁中／簡中／英文最低限度 current-state data notice；私訊 `/privacy` 毋須 email 或 member access，指定群組維持 explicit mention；兩者均不寫入 Bot SQLite 或消耗每日限額；`/start`、三份 README、維護／rollback 文件可找到；說明實際保存及 Telegram／Fly.io／OpenAI／SMTP／管理員 Telegram 接收，不虛構未批准的法律或 retention 承諾 | PR #29／merge `74d39f0`；Actions run `34760585478` 完整測試及 Fly deploy 成功；production v61／NRT machine started／encrypted `/data` mounted／四項 readiness passing／GH_SHA 相符；production container 7 項 notice／routing tests 通過；GCC owner 確認真實私訊及群組路徑均正常 |
| 2026-09-13 | PRIV-001A | P1 | 以 code、schema 及非敏感 production metadata 建立現行個人資料／data-flow 清冊；涵蓋六個 SQLite tables、session duplicate、Telegram／OpenAI／SMTP／Fly／GitHub、logs、admin notification、volume／snapshot／manual backup 及 public repo content；A–H 取代原本單一 PRIV-001，未決定或實作政策 | PR #27／merge `7148b17`；Actions run `34753531218` 完整測試及 Fly deploy 成功；production v59／NRT machine started／encrypted `/data` mounted／readiness passing／GH_SHA 相符；沒有讀 secret value、production row 或 Telegram 內容 |
| 2026-09-12 | OPS-001 | P1 | 補回不含敏感資料的 liveness／readiness／operations endpoints、Fly DB readiness check、Telegram webhook／backlog 監察、admin／deploy／machine 外部告警，以及完整 incident／rollback runbook | PR #22／merge `389322c`；Actions run `34651675306` 完整測試及 deploy 成功；production v54／machine started／Fly check passing／GH_SHA 相符；三個 endpoint 200、未授權 webhook 403；Telegram pending 0、無 last error；monitor run `34656207494` 成功、無 open incident |
| 2026-09-12 | QA-FACT-001 | P1 | 高風險資助政策問答改用繁／簡／英 deterministic link-first 與官方來源；一般 QA 移除內部百分制；明確區分公共／專項基金、Bot heuristic／人類決策，以及 Snapshot／實際執行 | PR #20／merge `96ca785`；Actions run `34644006225` compile、13 test files、Fly deploy 成功；production v52／machine started／GH_SHA 相符；容器內六類 route probe 正確；webhook pending 0、無 last error |
| 2026-09-11 | TEST-001 | P1 | 建立跨 Windows／Linux 的單一完整測試入口 `python -m tests`；逐檔隔離舊 executable suites 與 unittest，統一 UTF-8，消除 `tests/telegram` package shadowing；PR 與 main deploy 共用完整 gate；main ruleset 無 bypass 並要求 `Verify release` | PR #19／merge `38b747b`（PR #18 只合併至中間分支，故由 #19 正式帶入 main）；Windows 完整 suite 連續兩次通過、legacy discovery 33 tests；Actions run `34514061374` Linux gate／Fly deploy 成功；production machine v51；Node 20 action warning 留待 RELEASE-001 |
| 2026-09-10 | DATA-001 | P0 | Fly scheduled snapshots 已核實並保留 14 日；SQLite online backup／manifest 驗證工具、runbook、RPO 24h／RTO 2h、owner 及季度演練規則已建立；不同 zone restore drill 成功 | PR #15／merge `15932a4`；Actions run `34418412224`；production machine v48；on-demand snapshot 還原後 integrity OK、外鍵 0、migration 1–4、row counts 與 production 一致；臨時資源已清理；離站 object storage 待 `PRIV-001H` 與 owner 決定 |
| 2026-09-10 | GROUP-ACCESS-001 | P0 | 指定 GCC 群組已開放 mention-only、免 email 的一般 QA；不升級帳戶，不開放申請／管理；private／group／user／topic session 隔離 | PR #13／merge `f60825e`；Actions run `34169493168`；production `GCC_GROUP_ID=-1003962128595`；未驗證 regular user link-first E2E 成功；group session 為 general、2 messages、無 private session／draft 污染 |
| 2026-09-08 | SEC-001 | P0 | BotFather 舊 Telegram token 已 revoke；新 token 只透過 Fly secret 更新；machine v44 正常啟動 | 新 token `getMe` 200；`setWebhook` 200；webhook pending 0、無 last error；logs token 已 redacted |
| 2026-09-08 | SEC-002 | P0 | Telegram webhook 已設定長隨機 secret 並驗證來源 header；錯誤或缺少 secret 的 POST 被拒絕 | PR #12／merge `4760b24`；production `setWebhook` 200；secret header smoke test |
| 2026-09-07 | FLY-001 | P0 | Webhook 改為 `0.0.0.0:8080`；app/volume 統一 `nrt`；SQLite 掛載 `/data`；只保留一部常駐 machine；部署前有基本 test gate | PR #10／merge `e1e4a63`；Actions run `34065609326`；Fly machine v41 started/host ok；public webhook GET 405 |
| 2026-09-07 | LOG-001 | P0 | 修正非字串 URL logging argument 的 Telegram token redaction；production logs 抽查無 raw token | `tests/test_logging.py`；PR #10；production log assertion |
