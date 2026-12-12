# GCC Telegram Agent Project Log

這份日記記錄已核實的產品、技術、營運與 public-goods 決策。它不是待辦清單；
尚未完成的工作及其唯一執行順序，以 [`docs/todo.md`](todo.md) 為準。

## 2026-12-12：RELEASE-DRILL-001 隔離演練完成

- PR #106 合併為 `62ee467222c4fa34cd171e6331dd361eb15fa042`；[main run 48813776610](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48813776610) 的 `Verify release` 與 `Deploy app` 成功。GCC owner 指定的後備操作員以自己帳號在 `main` 手動執行 [隔離演練 run 48953350804](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48953350804)，工作流程成功；操作員帳號、映像 ID 與 UTC 時間保存在本機 Git-ignored 私有名冊。
- 演練按 current → known-good → current 切換兩個可追溯映像，三段共用一次性 SQLite；每段 schema version 6、SQLite quick check 為 `ok`，`/healthz`、`/readyz`、`/opsz` 均回傳 200。三段耗時 13、11、12 秒，包含容器停止時間；沒有失敗步驟。2026-12-12 唯讀複核 production 三個健康端點亦均為 200。GCC owner 接受指定操作員手動執行加上工作流程自動核對，作為社區 Bot MVP 的訓練與驗收，不再要求額外人工摘要；`RELEASE-DRILL-001` 移至 Done。
- 演練沒有 production Fly rollback、真實 Telegram 回覆、正式 SQLite volume、token 或用戶流量；Bot／Telegram 初始化由本地 probe 模擬。這次只驗證所選兩版本的基本資料庫與 ops 相容性，不保證未來 schema 的回退。正式環境演練仍須另定維護時間及授權，出錯時依 operations runbook 停止並記錄失敗 run。

## 2026-12-11：RELEASE-DRILL-001 隔離演練準備中

- GCC owner 指定一名現有 GitHub write 協作者作為後備操作員人選；GitHub 唯讀核對其 repository 權限為 write。這不授予 Fly、正式資料或新的部署權限。姓名與演練狀態只記於本機 Git-ignored 私有名冊。
- 準備手動觸發的 GitHub runner 隔離演練：用 PR #104 合併版本作 known-good，以工作流程執行時的 main commit 作 current，兩個 Docker 映像依序 current → known-good → current 共用一次性 SQLite。以映像內的資料庫及 ops 模組檢查 schema、SQLite quick check、三個 HTTP 健康端點和切換時間；Bot／Telegram 狀態由本地 probe 模擬。沒有 production token、volume 或真實流量。此時尚未執行演練，不把準備工作標為完成。
- 待工作流程合併並由後備操作員親自執行、核對 Actions、image SHA、端點、logs、schema compatibility 與時間後，才可依結果關閉 `RELEASE-DRILL-001`。隔離演練不代替正式 Fly rollback 或實際 Telegram 問答驗收。
- PR #106 預演的 [隔離演練 run 48668967773](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48668967773) 與 [Verify release run 48668967429](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48668967429) 均通過。預演三段依序使用 current／known-good／current 映像；每段 schema version 6、SQLite quick check 為 `ok`，`/healthz`、`/readyz`、`/opsz` 均回傳 200，三段耗時分別為 12、11、12 秒（含容器停止時間）。預演只驗證 PR 的隔離步驟，後備操作員的 main 手動演練仍待進行。

## 2026-12-11：IMAGE-CONTEXT-001 建置上下文修補驗收

- PR #104 合併為 `a59066728ee2284964f2b7e98e6cfd798e6be425`。PR Actions run `48565368461` 的 `Exclude local private files` 與 run `48565367671` 的 `Verify release` 通過；main Actions run `48659571744` 的 `Verify release` 與 `Deploy app` 均成功。2026-12-11 唯讀檢查 production `/healthz`、`/readyz`、`/opsz` 均回傳 HTTP 200。沒有讀取 production SQLite row 或本機私有檔內容。
- `.dockerignore` 阻止以本機工作目錄建置時把 Git 歷史、`internal/`、備份及環境檔帶入新映像；隔離 Docker 檢查只用了無敏感資料的 sentinel。舊映像是否包含私有檔仍未核查，不應視為已清除。若映像缺少必要程式，應修正 ignore 規則後重建；不能直接撤銷排除規則作為 rollback。`RELEASE-DRILL-001` 現為下一項。

## 2026-12-10：IMAGE-CONTEXT-001 建置上下文缺口（修補前紀錄）

- 準備 `RELEASE-DRILL-001` 時發現 Dockerfile 使用 `COPY . .`，原 `.dockerignore` 排除了環境檔及部分測試資料，卻未排除本機 `internal/private/`、備份與 `.git`。本機建置可能把私有資料或歷史物件放入映像；這是建置邊界風險，尚未聲稱任何 production image 已實際包含它們。
- 新增 `.dockerignore` 排除規則及專用 GitHub Actions check：只建立無敏感資料的 sentinel，建置映像後檢查私有路徑不存在、`main.py` 仍存在；不啟動 Bot、不使用 Telegram／Fly token 或 production volume。需在 PR 及 main 驗證後，才把 `IMAGE-CONTEXT-001` 移入 Done。
- 原有 Git history／公開 fork 的後續處理仍依 owner 決定暫緩；本修補只防止未來建置繼續打包這類本機內容，不清除已建映像或公開 Git 歷史。

## 2026-12-10：REPO-GOV-001 審核門檻 MVP 決定

- PR #102 合併為 `3ffc88215fd5c007adf03f0cdd83071696674375`；main Fly Deploy run `48546966397` 成功，GitHub CODEOWNERS parser 回報 0 個錯誤。四位列名帳號目前分別為一位 admin、三位 write 共同部署人員。
- GCC owner 明確選擇維持 main ruleset 的 0 人強制批准；CODEOWNERS 只發出審核請求，不作 merge gate。這是 MVP 取捨，不應描述為「敏感路徑已強制獨立審核」。PR、`Verify release`、討論解決及禁止 force push 的既有規則維持。
- GCC owner 決定將 backup operator 的指定和非 production 演練併入下一項 `RELEASE-DRILL-001`，屆時選人並更新私有 access register；訓練不自動授予 production 存取。`REPO-GOV-001` 依此 MVP 範圍移至 Done。若日後要啟用強制審核，需另作 owner 決定及驗證實際規則。

## 2026-12-10：REPO-HISTORY-001 只讀盤點與 owner 暫緩決定

- 只讀核對確認：主儲存庫的舊版本仍在 Git 歷史；一個公開 fork 的現行來源檔仍與清理前版本相同。沒有讀取或重新輸出舊存取值；錄影來源是否仍有效未知。
- 核對到 fork 帳號具本 repo 協作者身份，尚未聯絡或改動 fork。更完整的路徑、雜湊與協調草稿只在本機 Git-ignored 私有審計。
- GCC owner 決定先暫緩 fork 舊錄影後續處理、繼續主版本。`REPO-HISTORY-001` 移出 active queue 而未標完成；待來源存取核實與 fork 協調時重啟。沒有改寫 Git 歷史、撤銷存取或改動 production。

## 2026-12-10：REPO-GOV-001 主版本治理文件與審核路徑草案

- 從已合併的 `main` 建立短期分支及 draft PR #102，補單一 Agent 工作指南、薄入口檔、PR 模板與只涵蓋部署／權限／問答／證據等敏感路徑的 CODEOWNERS。GitHub 唯讀核對顯示一位 admin、三位已獲 owner 接受的 write 共同部署人員。
- 2026-12-10 main ruleset 仍是 PR、`Verify release`、討論解決，但 required approval 為 0，code-owner review 關閉。CODEOWNERS 合併後會提出審核請求，但未改 ruleset 前不構成合併門檻。另補緊急修復與 backup operator 訓練／換人程序；實際 backup 人選與權限尚未指定。
- 此階段沒有更改 GitHub 權限、規則、Fly、Bot runtime 或 production；待 PR 合併後核對 CODEOWNERS，是否啟用強制審核則由 owner 另定。後續 MVP 決定見上方，不得憑文件宣稱審核門檻已生效。

## 2026-12-10：QA-LIMIT-001 群組問答配額修正驗收

- PR #100 合併為 `d38e47250c03c9e2fc8b84da909d33e191c59700`。群組命令在配額檢查前忽略；只有 `@Bot` 的空提問仍先檢查封鎖狀態，但提示補問題不扣配額；真正問題維持原本的封鎖與每日 20 條配額流程。私訊路徑、限額數值與 SQLite schema 未改。
- 本機 `tests.telegram_bot.test_group_mentions` 的 16 項及完整 `python -m tests` 的 33 個測試檔通過；新增斷言直接核對空提問與命令不呼叫扣額函式、封鎖者維持靜默、正常問題扣一次。main [Actions run 48408637522](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48408637522) 驗證及部署成功，之後唯讀查得 `/readyz`、`/opsz` 均為 HTTP 200。
- GCC owner 確認指定群組的空 `@Bot` 訊息獲提示補問題、`/status` 無回覆、正常 GCC 問題有回答。此為可見行為驗收；沒有直接讀取 production 個人配額或收集對話截圖。`QA-LIMIT-001` 移入 Done。若有回歸，可 revert PR #100 的單一修補 commit；沒有資料遷移或設定變更。

## 2026-12-10：COHORT4-FACT-001 截止後正式問答驗收

- GCC owner 確認 Cohort 4 申請已截止，並在 Bot 私訊及指定 GCC 群組分別詢問「Cohort 4 還能申請嗎？」；兩處均回答公告申請期已過，沒有聲稱仍開放。此為 owner 的文字驗收確認，沒有收集或上傳對話截圖。
- 已合併的 PR #51（merge `40fd644`）提供有來源的 OPS、選拔因素、計劃時間表、推薦條件及日期防線；`tests/qa/test_cohort4.py` 涵蓋截止前後與計劃／實際結果的界線。`COHORT4-FACT-001` 已達出口條件，移入 Done；本次只整理文件，不改 Bot runtime。
- 官網公共基金頁仍顯示舊四類及「本輪申請正在開放中」。網站內容負責人稍後處理 `COHORT4-WEB-001`；Bot 的 Cohort 4 截止後問答驗收不以網站更新為前提。

## 2026-12-10：RELEASE-001 main 部署與 image 追溯驗收

- PR #97 已合併為 `ccd3ee2971952750f8e94b7d340926d277e543e6`；[main Actions run 48397359353](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48397359353) 的完整驗證及 Fly 部署均成功。固定版本的 Action 與 `flyctl 0.5.14` 在 PR 和 main 均通過；PR event 沒有部署。
- 部署後唯讀 `flyctl image show -a gcc-public-goods-bot --json` 顯示 Machine `7813de2bdd3638` 的 `GH_SHA` 等於合併 commit，image digest 為 `sha256:e333bfda9f876df652cca8f6e4d0ed4517462a1e9a37afb1e9bc019b24b66398`；三個公開健康端點 `/healthz`、`/readyz`、`/opsz` 均回傳 200。已滿足 `RELEASE-001` 的 MVP 出口條件；實際 rollback／roll-forward 演練留在獨立的 `RELEASE-DRILL-001`。

## 2026-12-10：RELEASE-001 MVP 版本固定（待 main 驗收）

- 逐一核實五個 workflow 的外部 Action tag／branch 所指向的完整 commit SHA，並改用 SHA；Fly setup Action 固定在本次審視的 `master` commit，CLI 在 PR 與 main 兩個 job 均指定 `0.5.14`。PR gate 會先驗證工具安裝與版本，main deploy 仍須等相同 gate 通過。
- 以唯讀 `flyctl image show --json` 查得變更前 production Machine 的 `GH_SHA=cdf843bc038504b0f3de4e4a0fbbd7e9dd1b9206`，與 PR #96 的 main merge commit 相符；此為現行追溯基準，不代表本次 workflow 變更已部署。合併後仍需比對新 main run 與 image label／digest，才可關閉 `RELEASE-001`。
- 本次不變更 Bot 程式、SQLite、secret、Fly volume 或 rollback 機制。Action／CLI 更新走一般 PR 與完整驗證；如部署後有問題，按 operations runbook 用上一個已核實 image 還原。

## 2026-12-09：PRIV-001H 社區 Bot MVP 收尾決定

- GCC owner 指定管理員告警聊天是與 Bot 的一對一私訊，並確認搜尋未找到舊申請通知。owner 決定 15 筆舊 Fly 個人 token 暫時保留，逐筆用途與撤銷安排轉至 `FLY-TOKEN-001`；不建立新離站備份。這是已記錄的 MVP 風險接受，不代表舊 token 無效或歷史副本絕不存在。
- 已把實際 Fly、GitHub 部署人員、快照、token 類別及副本核查結果填入本機 `internal/private/production-access-register.md`，並以 `.gitignore` 排除整個 `internal/private/`。名冊不存 credential 值；`git check-ignore` 已驗證排除生效。公開 repo 僅記彙總結果與空白模板。
- 據此將 `PRIV-001H` 按普通社區 Bot MVP 範圍移至 Done；保留 Fly 控制台 5 日文字與 CLI 14 日 metadata 的差異，任何實際還原前須重查選定快照。未曾撤銷舊 token、修改 Fly 權限或讀取用戶內容。

## 2026-12-09：PRIV-001H 快照狀態與 volume 副本核對

- Fly 控制台的 `gcc_agent_data` 頁仍寫「每日快照、保留 5 日」。已掃描的 Fly CLI 唯讀 `volumes show` 則顯示 `Scheduled snapshots: true`、`Snapshot retention: 14`；`volumes snapshots list` 列出的 14 筆快照均為 `created`，逐筆 `RETENTION DAYS` 皆為 14，包括最近一筆。以 CLI 的 volume 與逐筆 metadata 記錄目前設定，同時保留控制台文字不一致的事實；這不等於已逐筆實測還原。既有隔離還原演練見 `DATA-001`。
- 經 Fly SSH 唯讀列出 production `/data` 根目錄，只有 live `gcc_agent.db` 及非備份目錄，沒有 `/data/backups`。沒有開啟資料庫、列出用戶紀錄、建立／還原快照或修改設定。這不排除其他路徑、舊還原 volume、個人電腦或第三方服務上的副本。GCC owner 對舊離站副本與管理員 Telegram 舊申請通知仍只能表示「應該沒有」，故兩者保持未核實。
- Fly app Tokens 頁仍顯示一筆新 app deploy token，到期 2027-12-08 18:42 UTC。個人 token 頁要求再次驗證帳戶，尚未進行逐筆用途核對；沒有撤銷 token。私有 access register 未完成，`PRIV-001H` 保持 P1。

## 2026-12-09：PRIV-001H 舊 Fly token 類別核對

- GCC owner 在 Fly 個人 token 頁完成重新驗證後，唯讀清單顯示 15 筆 legacy access token：6 筆標作 `flyctl`、8 筆 `UI (fly.io)`、1 筆 `Grafana (fly-metrics.net)`；多數名稱為 `n/a`。頁面只給建立時間和撤銷按鈕，沒有逐筆用途或最後使用時間，不能據此判斷哪筆仍被使用。
- 新版 Account Tokens 頁另列現行 app deploy token，以及一筆已過顯示到期時間的 `Flynthetics read-only token`。已驗收的 GitHub CI 部署使用新 app deploy token；這不證明 15 筆 legacy token 均無其他用途。本次沒有開啟 token value 或按撤銷。舊 token 的用途／必要撤銷及私有 access register 仍待 owner 核對，`PRIV-001H` 未完成。

## 2026-12-09：PRIV-001H 管理員聊天與舊副本範圍核對

- GCC owner 在接收 Bot 運維告警的管理員 Telegram 聊天搜尋「申請」「application」「submitted」，沒有找到舊 Bot 內申請通知；未複製聊天內容。這只描述目前可搜尋的該聊天，不證明歷史上從未傳送、其他聊天也沒有副本。
- Fly 控制台目前只列出 production app 的一個 volume；SSH 唯讀查得 `/data` 根目錄沒有 `/data/backups`。本機工作區、Downloads、Desktop 的指定資料庫檔名搜尋無結果；已連接 Google Drive 按 `gcc_agent.db`、`gcc_agent backup`、`sqlite` 搜尋檔名亦無結果。沒有打開資料庫或下載副本。其他帳戶、服務、不同檔名及已刪除檔案不在本次覆蓋範圍；GCC owner 仍不能肯定歷史上完全沒有手動／離站副本。

## 2026-12-09：PRIV-001H GitHub 部署權杖替換驗收

- GCC operator 在 Fly 的 `gcc-public-goods-bot` app 建立專用 deploy token，並自行替換 GitHub repository Actions secret `FLY_API_TOKEN`；沒有向此 repo、PR 或對話提供 token value。Fly app Tokens 頁面顯示一筆新 token，有效期至 2027-12-08 18:42 UTC；GitHub secret metadata 顯示更新於 2026-12-08 18:43:51 UTC。到期續期由私有 access register 跟進。
- 經 GCC owner 同意，重跑已合併的 `main` workflow [run 48132760496](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/48132760496) 的同一 commit `5e9e44e`。第 2 次 attempt 的 `Verify release` 和 `Deploy app` 均成功；Fly 控制台顯示唯一 NRT Machine 已於 2026-12-08 20:01 UTC 更新至 release v126，狀態為 Started。
- 重跑後公開 `/readyz` 回傳 HTTP 200，application、webhook、database、Telegram 初始化四項均為 true；GCC owner 亦確認私訊 Bot 問「GCC 是甚麼？」獲正常回覆。舊 Fly 個人 token 沒有撤銷，其用途仍未逐筆確認。
- Fly volume 仍為附著於同一 Machine 的加密 1 GB volume；控制台顯示每日 snapshot、目前保留 5 日，最新可見建立於 2026-12-08 15:09 UTC。頁面仍不顯示逐筆狀態及可還原性，故只按 5 日規劃。手動／還原副本、管理員 Telegram chat 歷史通知及私有 access register 仍待核對；`PRIV-001H` 保持 P1。

## 2026-12-08：PRIV-001H Fly 快照唯讀複核

- Fly production 控制台顯示 `gcc_agent_data` 為加密、已附著單一 NRT Machine 的 1 GB volume；快照頁寫每日建立、保留 5 日，最近列出的一筆時間為 2026-12-07 15:08 UTC，也列出約 14 日前的舊項目。`How to use?` 只顯示從所選 snapshot 建立新 volume 的指令，並沒有顯示該筆狀態或成功還原的證據。
- [Fly 官方快照文件](https://docs.fly.io/volumes/snapshots/)說保留期可設定為 1–60 日，修改只影響新快照、不改已有快照。這可以解釋為何目前頁面寫 5 日而仍列出較舊項目，但未證明本 volume 曾改過設定，亦未證明舊項目可還原。現行規劃只按頁面標示的 5 日，不承諾 14 日；逐筆 `status`／`retention days` 及實際可還原窗口仍待核對。
- 控制台的目前 app configuration 沒有 `mounts.snapshot_retention` 項目。本機 `fly.exe` 是指向不存在的 `flyctl.exe` 的連結，故本次沒有成功執行 CLI 的唯讀 `volumes show`／`volumes snapshots list`；沒有建立或還原 snapshot、修改設定或讀取 SQLite 內容。`PRIV-001H` 仍在 Next up，後續用可運作的 CLI 或 Fly 支援核對逐筆狀態，另處理 token、舊副本、管理員 chat 與私有 access register。

## 2026-12-08：ACCESS-002 優先級調整

- GCC owner 同意把 `ACCESS-002` 由 P1 後移至 P2。現時指定群組的私人問答每次即時查核成員資格，退群後下次查核即不再獲得一般問答資格；普通閒置身份已有 90 日清理。`ACCESS-PAY-001` 已完成 operator-only `/block`／`/unblock`、操作紀錄與即時撤銷測試。
- 尚待處理的是人工授予的特殊身份及封鎖紀錄應在何時降級、撤銷或保留，以及誰執行與核對。這是後續身份治理工作，不代表退群者仍可使用一般問答；`ACCESS-002` 保持 Next up，`PRIV-001G` 仍以它為依賴。本次只調整待辦與記錄，不更動 Bot 權限、清理程式或 production 資料。

## 2026-12-08：PRIV-001H 最小存取與副本核對

- GCC owner 決定保留現有 3 位 GitHub write 協作者，列作共同部署人員；指定 `PRODUCTION_ACCESS_OPERATOR` 負責日常直接資料操作。GitHub Actions 的間接 production 路徑因此被明確接受，不能稱只有一人具有效存取；共同部署名單及日後換人記錄應保存在私有 access register，公開 repo 不列帳號。
- Fly 控制台唯讀核對：production 個人組織 Team 只有 1 名 Admin，沒有其他成員；組織 Tokens 及 app Deploy Tokens 頁面均顯示沒有該類 token，舊個人 access token 頁面則列出 11 筆，尚未確認用途或哪筆對應 GitHub Actions。加密 `gcc_agent_data` volume 附著唯一 Machine，頁面列出每日 snapshots，最新可見建立時間為 2026-12-07 15:08 UTC；頁面文字寫保留 5 日，但清單仍有約 14 日舊項目，不能據此宣稱 14 日可還原。未讀取 token 值、SQLite row 或 logs 內容，也未修改 Fly 設定。
- GCC owner 確認目前不能判定是否仍有手動／離站 SQLite 或還原副本，也不能判定管理員 Telegram chat 是否仍有舊申請通知；決定 MVP 暫不建立新離站備份。Fly snapshot 保留 14 日是先前文件紀錄；本次控制台顯示的文字與清單不一致，故有效保留期仍待核對，沒有把未知當作零。
- GitHub repository API 唯讀核對：1 admin、3 write 協作者；main ruleset active、PR 與一項 status check 必要、沒有 bypass，但 required approving reviews 為 0。Actions 存在 repository 層級的 `FLY_API_TOKEN`，main deploy workflow 會使用它；沒有 `production` environment。因此 write 協作者有間接改動 production 部署的路徑。未輸出帳號清單或 secret value。
- 補上社區 Bot MVP 的 logs review、provider／管理員 chat 邊界、暫存副本處理及離職／換人撤權步驟；備份 runbook 的個人帳號改為可更換的 `PRODUCTION_ACCESS_OPERATOR` 角色。這次只有文件變更，沒有修改任何實際平台權限、Bot、secret 或 production 資料。舊 token、現存副本、chat、快照保留期及私有 access register 未核對，`PRIV-001H` 保持 Next up。

## 2026-12-07：PRIV-001H production 資料存取負責人決定

- GCC owner 指定目前由本人暫任 production 資料存取負責人；公開文件只使用可變更的角色鍵 `PRODUCTION_ACCESS_OPERATOR`，個人帳號與實際平台角色留在 GCC 私有 access register，日後換人更新該 register。公開 repo 只提供空白模板。
- 角色鍵不是 Bot 環境變數，也不會自動授予或撤銷 Fly、GitHub、備份或 Telegram 權限。實際帳號清單、唯一存取的核實、備份／logs／第三方邊界及撤權仍屬未完成的 `PRIV-001H`；本次不更動平台權限、Bot 行為或 production 資料。

## 2026-12-07：PRIV-001G 優先級調整

- GCC owner 決定將用戶主動查閱、匯出及刪除資料流程 `PRIV-001G` 由 P1 後移至 P2，排在現有 P1 工作及 `PRIV-001H` 之後。原因是 `PRIV-001F` 的 30 日一般問答與 90 日合資格閒置身份 live SQLite 定期清理已運作；`PRIV-001G` 仍須依賴 `ACCESS-002` 的身份生命週期及 `PRIV-001H` 的備份／外部副本邊界。
- 本次只調整待辦次序，沒有建立查閱／匯出／刪除入口、改變保存期限或處理 production 用戶資料。現有定期清理及 `/privacy` 告知維持原定範圍；`PRIV-001G` 尚未完成。

## 2026-12-07：ADMIN-CMD-001 管理員命令獨立權限與 production 驗收

- PR #85 已 merge（`fbcb62f`）；main [Actions run 47717999272](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/47717999272) 的 Verify release、完整 32 個測試檔與 Fly deploy 均成功。本地同一完整測試入口亦通過。
- 私訊 `/status`、`/update_values` 現在先走獨立管理權限檢查，不依賴指定群組成員資格，亦不消耗每日 20 條問答配額；封鎖仍拒絕。`ADMIN_USER_ID` 保留兩個命令及唯一身份操作員權限；可選 `ADMIN_COMMAND_USER_IDS` 只增列這兩個命令的管理員，不授予 `/grant`、`/block`、`/unblock`。正式環境未配置額外管理員。
- GCC owner 真實 Telegram 私訊驗收：原管理員的 `/status`、`/update_values` 均正常；普通測試帳號的 `/status` 顯示只供指定管理員使用。只記錄結果，不上傳截圖、帳號 ID 或對話原文。新增／移除管理員、封鎖及已用完問答配額的情況由自動測試覆蓋，未為驗收在 production 增列帳號或耗盡配額。
- 驗收後公開 `/healthz`、`/readyz`、`/opsz` 均回 200。`ADMIN-CMD-001` 移入 Done；日後增加管理員須另行核准其 Telegram ID，更新設定並按 runbook 驗證及撤銷。若權限設定出錯，移除 `ADMIN_COMMAND_USER_IDS` 並重新部署；若命令路由出錯，按 runbook 回退程式版本。

## 2026-12-04：2026 官網捐贈數據接入及 production 驗收

- GCC content owner 指定官網首頁「捐贈數據」為 Bot 可用來源，確認它是 2026 年更新，與《2023–2025 公共物品之路》歷史報告分開；官網未列統計截止日，答案只說官網目前顯示。2026-12-04 核對首頁及 owner 截圖：`$1.15M+`、項目 `45+`、直接捐贈與配捐 `100+`、捐贈人次 `100+`、營運成本 `26%`，以及六分類和五地區展示值。
- 新增獨立核准的靜態資料投影與確定性問答，保存來源、查核日期及缺少截止日的界線；不執行即時爬取，也不把它冒充實際撥款、milestone 驗收或現時累計。地圖總和 1,039K USD 與分類展示值不同，沒有獲核實的對賬口徑，Bot 不加總或推測差異。歷史報告和 2026 官網各用自己的來源。
- PR #80 已 merge（`28a41db`）；main [Actions run 47163084306](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/47163084306) 的 Verify release 與 Fly deploy 均成功。合併後 `/healthz`、`/readyz`、`/opsz` 均為 200，ready 包含 application／webhook／database／Telegram 初始化，ops 顯示 `recent_incident: false`。本地完整 31 個測試檔、兩項資料 validator、compile 通過；最後的相關路由測試 32 個通過。
- GCC owner 的真實 Telegram 私訊驗收：一般捐贈額問法回覆官網 `$1.15M+`、`45+`、`100+`、`26%`、查核日期及無統計截止日界線；地區問法列出北美 26K、拉美 10K、歐洲 209K、其他亞洲 269K、中國 525K USD，並明言不可自行加總為官網總額；歷史問法仍引用 2023–2025 報告及其舊地區金額。指定群組明確 mention 的歷史問法亦回覆同一歷史報告與來源。分類細項及當前數據的群組 route 已由自動測試覆蓋，未作逐題真實群組測試。只記錄文字結果，不上傳截圖、用戶 ID 或對話原文。
- `DONATION-DATA-001` 移入 Done。官網沒有提供可核對的統計截止日或地圖總額對賬口徑；日後網站數字變更仍須 content owner 再審並透過 PR 更新靜態投影。

## 2026-12-03：問答發送兜底（本地驗收通過，提交 PR）

- PR #78 review 跟進：同步包含 #77、#79 的 main `06b4475`，解決本日誌衝突並保留雙方記錄；分段改為優先換行／空白，另保護緊貼中文、可容納於單段的來源 URL。超過 4,000 UTF-16 units 的無間斷 token 仍須硬切，已在 runbook 說明。新增網址跨界及行／詞邊界回歸測試；合併後本地完整 Verify release 的 compile、兩項資料 validator 及 30 個測試檔全部通過。GitHub CI 以更新後 PR checks 為準，未合併或部署。

- Owner 要求按優先級逐項優化，本次只處理 Telegram 發送可靠性。固定答案、AI 回答與付款地址安全回覆共用發送函式；短訊息維持原格式，明確 entity parse rejection 才以純文字重試一次。網路 timeout 等不自動重送，避免重複訊息。
- 長答案不再截斷，改用每段最多 4,000 UTF-16 units 的純文字依序發送，保留來源與尾句；按鈕只放最後一段，所有段落成功後才保存完整 exchange。分段中途失敗可能已有部分內容送達，不宣稱具備原子發送。
- 新增格式拒絕、無關錯誤、timeout、emoji 邊界、長答案及完整發送後保存的回歸測試；人工驗收與 rollback 見 operations runbook。本地完整 runner 共 30 個測試檔：29 個直接通過；運維 HTTP 測試初次因 sandbox 禁止本機 bind 而失敗，允許本機監聽後該檔 14 個測試全部通過。新增 7 個發送回歸測試、case/history validation 及 diff whitespace 檢查通過。獨立本地測試 Bot 的真實 Telegram 驗證已完成：私訊及新建私密測試群的 Markdown entity rejection 均實際觸發純文字重發成功；5,096 UTF-16 units 的中文／emoji 測試文字分兩段送達；私訊 whoami 顯示 qa: yes，私訊及群組 explicit mention 的 contact 固定答案均已目視確認。OpenAI Key 尚未配置，未驗證真實 AI 生成。本機啟動須先 load_dotenv 再 import app，避免 persistence 模組過早讀取預設 DB_PATH；測試使用獨立 test_local.db。測試群升級 supergroup 後已更新群 ID。Owner 已確認本地表現可接受並授權提交 PR；尚未部署 production，不將本項記為 production Done。

## 2026-12-03：QA-COUNT-001 production 私訊與群組驗收完成

- PR #77 已 merge（`d834a41`）；main [Actions run 47121989670](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/47121989670) 的完整測試及 Fly deploy 均成功。部署 log 顯示 Machine `7813de2bdd3638` 進入 started／good state，smoke 與 health checks 通過，DNS 核對成功。
- 合併後公開 `/healthz`、`/readyz`、`/opsz` 均回 200；application、webhook、database、Telegram 初始化及 backlog checks 正常，`recent_incident: false`。
- GCC owner 提供真實私訊及指定群組明確 mention 的同題測試截圖。兩者均引用《2023–2025 公共物品之路》報告期「支持項目 45+」，說明不是已實際撥款項目數或現時累計總數，並附報告來源；沒有再回答「63 個」。只記錄驗收結果，不上傳截圖或用戶對話內容。
- `QA-COUNT-001` 移入 Done。現時累計及實際撥款項目數仍未核實；本次修正沒有建立新的現行總數。

## 2026-11-28：群組資助項目總數回答待修正

- GCC owner 的真實群組 mention 測試確認新 Telegram 邀請尾句及公開群組預覽正常，亦發現 Bot 回答「已資助 63 個項目」。這個數字來自 `projects.yaml` 的 63 筆舊清冊；其中 55 筆仍為 `legacy_only`，清冊筆數不是已核實的資助或付款項目數。
- 已核准的《2023–2025 公共物品之路》僅列出報告期「支持項目 45+」；Cohort 4 公告的較新總數與報告期間／口徑未對齊，現時累計及實際撥款項目數不可由這些來源推算。
- `QA-COUNT-001` 提出移除舊清冊對 AI prompt 的總數暗示，並為通用總數問題提供附報告來源、明確時段與未知界線的短答。程式與測試尚待 PR merge 及 production 私訊／群組驗收；不能以此段日記宣稱線上回答已修復。

## 2026-11-24：PRIV-001F production 啟用與首次清理

- PR #73 已 merge（`3ff6f32`）；Fly release v105 部署完成，Machine started、health check 1/1，`/healthz`、`/readyz`、`/opsz` 均為 200，`recent_incident: false`。
- 啟用前唯讀預覽：待清理 session 33、相關 message 108；90 日閒置 user、email／challenge／credential 及例外候選均為 0。先建立並確認加密 volume 的 on-demand snapshot `vs_O0YMgQeYgVDtzaDZRA8yq35`（建立時顯示保留 14 日），才把 `RETENTION_CLEANUP_MODE` 設為 `apply`。
- 首次例行清理於 2026-11-23 16:44:50 UTC 成功：刪除 33 筆 session 和 108 筆相關 message，其他類別 0。之後唯讀預覽候選全為 0；SQLite `quick_check=ok`、foreign-key issue 0；總數由 6 user／42 session／152 message 變為 6／9／44。只讀 aggregate，沒有讀取或記錄任何用戶內容。
- 清理後三個公開健康端點維持 200，沒有 operations incident。GCC owner 於 2026-11-24 提供真實 Telegram 私訊及指定群組明確 mention 的正常問答截圖，兩條回歸路徑通過；紀錄只保存結果，不上傳截圖或對話內容。`PRIV-001F` 移入 Done，備份及外部副本仍由 `PRIV-001H` 跟進。Fly CLI 另外顯示對 8.8.8.8 的 DNS verification timeout，但 app health 與 Machine 更新正常。

## 2026-11-23：PRIV-001F live SQLite 清理實作待驗收

- 以已批准的社區 Bot MVP 政策實作 30 日 session／兩份訊息同步清理、90 日閒置普通身份清理、停用 email 資料清理，以及已撤銷 agent credential hash 清理。封鎖、人工管理身份及指定 operator 不自動刪除；意外出現的舊申請、無效時間與特殊身份 email／仍有效的 credential 跳過並發出不含內容的 operator alert。
- production 唯讀基線：6 個 user、42 筆 session、其中 33 筆超過 30 日；沒有符合 90 日規則的普通 user，也沒有 email、challenge 或 credential row；`messages` 共 152 筆，沒有 orphan message。這些是候選規模，不是已刪數量。沒有讀取訊息或個人欄位原值。
- 新程式預設 `off`，支援 `dry-run`／`apply`；每天在同一 transaction 執行，失敗回滾，只記錄 aggregate。合併 PR 後須先確認部署、執行唯讀預覽、建立並核實 on-demand snapshot，才開啟 `apply` 並做 production 回歸。未完成這些步驟前，`PRIV-001F` 留在 Next up，`/privacy` 不宣稱已自動清理。

## 2026-11-23：PRIV-001E 舊 Bot 內申請資料零筆核對與關閉

- GCC owner 指出目前沒有開放 Bot 內申請渠道，要求核實是否真的有舊申請資料；同意在零資料證據下關閉專項待辦，不為假設中的資料建立清理流程。
- Fly production SQLite 唯讀 aggregate：42 筆 session；`application`／`legacy_application_closed` 模式 0；有申請內容的 draft 0；`submitted_at` 標記 0；`agent_score` 標記 0；無效 draft JSON 0。沒有讀取或輸出申請內容、用戶身份或單筆紀錄。這只證明核對時的 live SQLite 狀態，不證明舊備份或管理員 Telegram 從未有副本。
- `PRIV-001E` 由 P1 待辦移至 Done；`PRIV-001F` 可按已批准的 30 日問答、90 日一般身份與停用 email 政策實作，不再以 E 為前置條件。實作前仍要以 aggregate 重查；若發現舊申請內容，跳過相關 row 並交 owner 核對。備份與管理員 Telegram 副本由 `PRIV-001H` 處理。本次只更新文件，沒有修改 Bot 行為或 production row。

## 2026-11-23：PRIV-001D 身份與已停用 email 的社區 Bot MVP 政策

- GCC owner 指示以可實行的普通社區 Telegram Bot 準則推進私隱工作。本 PR 提出 90 日閒置一般帳號清理：只適用未封鎖、human／regular、沒有舊申請或 agent credential 的帳號；再次互動可重建並重新查核群組資格。被封鎖、operator、agent 或人工管理身份不因閒置自動刪除，避免繞過撤權。
- 群組成員欄位只作最近一次查核狀態；不建立歷史成員檔案。已暫停的 email challenge 及 `users.email`／驗證時間列入清理目標，先以無地址 aggregate 核對任何舊人工權限依賴；存在例外時由 owner 核對。不重啟 email；agent credential 如存在先由 operator 核對並 revoke。
- 本 PR 只記錄政策，90 日與清除舊 email 以 owner merge 批准；沒有修改 Bot 或 production row。`PRIV-001E` 先決定舊申請資料，`PRIV-001F` 再實作清理並驗證；`PRIV-001H` 處理 operator audit 及備份副本。現有 `/privacy` 仍須如實描述尚未自動清理的現況。

## 2026-11-23：PRIV-001C 社區問答保存 MVP 決定

- GCC owner 要求按普通社區 Telegram 問答 Bot 的 MVP 設定可實行準則，不持續提高標準再要求程式追逐。具體政策寫入 `privacy-data-map.md`：私訊／群組及固定答案／AI 共用 30 日 live 問答保存期，從 session 最後活動起算；既有 `messages_json` 與 `messages` 同步到期清理。
- 沿用 30 分鐘 session timeout、最多 20 條同一 session 的 AI 上下文和現有 `/status` 當日計數；不新增分析、長期原文統計、個人興趣 profile 或 schema 去重。舊申請草稿與評分屬 `PRIV-001E`，身份／email 及 backup／provider 分別屬 `PRIV-001D`／`PRIV-001H`。
- 本 PR 只形成政策，沒有改 Bot、資料庫或 production 紀錄；30 日以 GCC owner 合併本 PR 作批准。`PRIV-001F` 才實作定期清理、基本測試與 production 驗收；在那之前，`/privacy` 仍須描述現況，不能聲稱 30 日已生效。

## 2026-11-22：ACCESS-PAY-001 production 權限撤銷及收款地址防線驗收完成

- PR #65（merge `7e3ed1a`）只容許指定 operator 在私訊執行身份及封鎖變更，加入與變更同一 transaction 的最小 `operator_actions` audit；PR #66（merge `784ad59`）補充收款問法攔截及 AI 輸出地址攔截。既有 runbook 記錄回退及撤權步驟。
- GCC owner 的真實 Telegram 測試：一般帳號的 `/grant`、`/block`、`/unblock` 均被拒；指定 operator 的 `/grant <測試帳號> regular`、`/block`、`/unblock` 有預期回覆。封鎖後私人問答被拒；owner 確認指定群組的 explicit mention 沒有回覆。解封後 `/whoami` 顯示 `qa: yes`，私人及群組問答恢復。
- 私訊／群組使用多簽、入金及英文 crypto 收款問法測試，均沒有提供地址或鏈別，而是指向 GCC 官方聯絡渠道。這是上述問法的真實 E2E；AI 輸出地址防線另由 PR #66 自動測試涵蓋，不以 Bot 產生地址作 production 測試。
- 2026-11-22 經 Fly SSH 唯讀查詢 production `operator_actions`，核對測試帳號有 `grant: unchanged (human/regular → human/regular)`、`block: changed (active → blocked)`、`unblock: changed (blocked → active)`；三筆 UTC 時間介乎 2026-11-20 23:35 至 23:37。記錄不包含帳號 ID、登入資料或訊息內容。這證明撤權與復原的正式環境 audit 已落盤；其他身份生命週期仍由 `ACCESS-002` 處理。

## 2026-11-17：停用 Bot 內申請與假精確評分（已部署並驗收現有 Telegram 入口）

- GCC owner 決定完全取消 Bot 內四步申請、百分制和管理員申請通知；正式申請只經
  [GCC 官網申請入口](https://www.gccofficial.org/application)的外部表格。
  公共基金與專項基金使用各自官方入口，開放狀態以網站現況核對。
- 移除舊收集／評分／通知程式和 `values.yaml` 舊 rubric；新申請按鈕是官方 URL。
  已留在 Telegram 的舊「開始申請／退出申請」按鈕改為表格交接，不顯示已提交。
- 舊 active 草稿，以及曾經提交但已轉為一般模式的 draft session，下次互動時只改
  `mode` 為 `legacy_application_closed`，保留原始 `draft_json`／`messages_json`；
  後續一般問答另開乾淨 session，不帶舊申請內容進 AI。舊資料保存、刪除、備份和
  管理員 Telegram 副本仍由 `PRIV-001E` 處理。
- PR #67 已於 2026-11-17 merge 至 main（`5b92f43`）。main Actions
  [run `44088712636`](https://github.com/Swiftevo/gcc-telegram-agent/actions/runs/44088712636)
  的 Verify release、完整測試與 Deploy app 均成功；部署 log 顯示 image
  `deployment-01M7MSMME1Y1KEZJPC0J9S1KEQ`，Machine `7813de2bdd3638`
  已啟動並通過 Fly smoke／health checks。公開 `/healthz`、`/readyz`、`/opsz`
  均回 200；`/readyz` 的 application／webhook／database／telegram checks 為 true，
  `/opsz` 沒有 recent incident。
- 目前本機 Fly CLI 沒有登入憑證，未直接核對 production SQLite、secrets 或
  Machine 的後續版本狀態；本次沒有刪除舊資料。
- GCC owner 提供合併後真實 Telegram 截圖：群聊 mention「專項基金如何申請？」
  回覆官方 `/application/special`；私訊「公共基金如何申請？」回覆
  `/application/public` 並顯示「查看官方申請表」URL 按鈕；私訊
  「如何申請資助？」回覆官方 `/application` 總入口。三則均說明正式申請只經
  外部表格、Bot 不收集或評分，沒有顯示已提交或要求填寫項目資料。
- Owner 找不到舊 Telegram「開始申請／退出申請」按鈕，故該歷史 callback
  沒有 production E2E；本地與 PR CI 已測兩種舊按鈕只作表格交接，保留
  draft 原始 JSON。管理員私訊 `/status` 的真實截圖不再列出「新申請」計數。
  現有私訊、群聊、管理員狀態入口均已驗收；未能找到舊按鈕及未直接查看
  production draft row 是記錄在案的驗收限制。`REVIEW-001`／`APP-001` 移入 Done；
  舊資料的保存、通知副本及清理由 `PRIV-001E` 繼續處理。
- 本地全套 28 個測試檔通過；另以 6 個針對性測試確認舊草稿、舊按鈕、失去資格
  用戶及公共／專項基金連結。案例及歷史資料驗證器均通過。

## 2026-11-07：發佈前權限與收款地址風險修復（首 PR 已 merge；後續修補與 production 驗收待完成）

- PR #65／merge `7e3ed1a`：main Actions `42298954733` 的 Verify release、Deploy app 與
  Machine health check 均成功；公開 `/readyz`、`/opsz` 均回 200。Fly CLI 在本機無
  可用 auth token，因此未直接查詢 production audit row 或 Machine image SHA。
  真實 Telegram 權限及錢包問答 E2E 仍待 operator／測試帳戶確認。
- Merge 後擴充問法測試發現「GCC 入金地址」及「Where can I send crypto to GCC?」
  未被第一層詞彙路由攔截；另開後續修補，擴充入金、收錢、轉幣與 GCC 地址問法，
  並在 AI 產生完整鏈上地址時，於傳送及儲存之前改用固定安全回覆。

- 內測／審計發現 `/grant` 讓指定群組的一般成員改變他人身份；router 宣告的
  `/block`、`/unblock` 尚不能實際撤銷權限。改為只有 `ADMIN_USER_ID` 指定的
  Telegram operator 可於私訊變更既有用戶；無 operator 設定時 fail closed。
  將授權、封鎖／解封及最小 audit 放入同一 SQLite transaction。一般成員仍可因
  現行群組成員資格問答，故真正即時撤銷使用 `/block`。
- 錢包／收款地址類問題先於一般 AI 路由回覆，明說 Bot 沒有獲批的現行收款地址與
  鏈別，請向 GCC 官方核對；2024 年公開多簽資料不能推定為現行支付指令。沒有將
  歷史地址加入知識庫或答覆。
- 本地針對性測試涵蓋非 operator 拒絕、授權／復原、封鎖／解封、audit 原子性、
  私訊／群組錢包問答與 AI bypass。正式完成仍需完整回歸、PR merge、production
  私訊／群組 E2E 與 audit 確認；在此之前不擴大群組。

## 2026-10-25：QA-ROUTE-002 跨計劃比較追問缺口（已合併／production 問答驗收）

- PR #61 的第一輪來源選擇已通過真實私訊／群組驗收，但 owner 再追問「你能比較兩者的不同之處嗎？」時，Bot 沒有從上一輪澄清辨認 2025 高校 Web3 與 2026 高校 Builder，轉交一般 AI。真實回覆中「2025 評審相對簡單」等比較未由已審核資料支持，亦未逐一引用兩個計劃來源；先前 `QA-ROUTE-001` 的完成證據只覆蓋第一輪回答，不涵蓋這種追問。
- 修復方向：只在兩個來源均通過既有 bot-QA 審核閘門時生成有限的跨計劃比較；以來源欄位區分 2025 的 30,000 USD 治理核准計劃池與當年單個社團的 2,000–3,000 USD 公告範圍，以及 2026 的分類單項上限。2025 缺可比評審權重，不推定哪一屆較易通過；兩年資料都不能證明個別獲批或實際撥款。
- 同一 session 的緊接澄清追問若仍無法辨認對象，繼續要求澄清，不交給一般 AI 補寫；直接明確要求比較則毋須先要求拆開問題。
- PR #63／merge `53fef76`；本機完整 26 個測試檔及 main Fly Deploy run `40134430123` 成功。owner 香港時間 2026-10-25 05:31 私訊先得到澄清，再追問「你能比較兩者的不同之處嗎？」並收到附來源的固定比較；05:38 在指定群組 explicit mention 直接比較兩計劃，亦收到相同內容，Snapshot、GCC 公告及 2026 計劃附錄三條連結完整顯示。兩次均沒有「2025 評審較容易」或無證據的個別撥款說法。
- 群組真實測試後公開 `/readyz`、`/opsz` 均為 200，`recent_incident: false`。這只驗收這一組已核准計劃的直接比較與緊接澄清追問，不等於所有跨來源自然語言問題均已覆蓋。

## 2026-10-25：跨來源問答路由修正（已合併／production 問答驗收）

- 真實群組問「ETH City 2025 的治理核准額度」卻回了報告中的通用治理流程；本機重現顯示歷史報告選擇器先遇到「2025＋治理」就返回，沒有比較題目明確指向的已審核 2025 ETH City 案例。其他具名案例、來源追問及跨年度問題也有同類錯路由風險。
- QA 現先收集候選來源，再按明確項目、年份及證據範圍選擇。具名已審核案例優先於通用治理／Snapshot 規則；報告獨有的覆蓋地區數據繼續由報告回答；跨不同計劃或含混的來源範圍先澄清。未經審核案例不能因此進入 Bot 回覆。
- PR #61／merge `93da9ae`；新增跨來源、跨語言、來源追問與多計劃回歸測試，完整 26 個測試檔及 main 的 Verify release／Deploy app（Actions `40131131957`）均通過。
- owner 於香港時間 2026-10-25 04:46 私訊、04:47 指定群組 explicit mention 詢問「ETH City 2025 的治理核准額度」，兩者均回答 ETH City／高校 Web3 各 30,000 USD，清楚區分治理額度與個別核准、實際撥款，並附兩份歷史來源；04:47 私訊「ETH City 2025 覆蓋多少地區」回答報告期內 6 個地區並引用歷史報告；04:49 私訊比較 2025 高校 Web3 與 2026 高校 Builder，Bot 請用戶分開指定計劃，沒有混用申請資料。
- 真實測試後公開 `/readyz`、`/opsz` 均為 200，`recent_incident: false`。這組驗收只確認上述路由和證據邊界；未對所有自然語言問法或未審核案例作全面驗證。

## 2026-10-24：2025 ETH City／高校 Web3 雙資助線歷史問答審核（已 merge／production 問答驗收）

- GCC content owner 核准共享 Snapshot 提案與 GCC 公開微信公告作 Bot 歷史問答來源，並確認兩條獨立資助線各 30,000 USD 為治理核准的計劃額度。保留原提案各線申請上限與用途；不推論個別申請已獲批、實際撥款、活動成果或現仍開放申請。
- 兩份 public extract 升為 human-reviewed／approved、僅允許 `bot_qa`；共享 funding-programme case 升為 `reviewed`，而非把它當成單一獲資助項目。申請評審仍未授權。
- 固定繁／簡／英問答要求明確提及 2025 年及 ETH City 或高校 Web3，避免覆蓋 2026 高校 Builder 現行資料。ETH Beijing 2025 只確認屬 ETH City 線，未核實個別金額、日期與結果。PR #60 合併後，由 PR #61 修正跨來源路由，2026-10-25 的私訊／群組真實問答已驗收；證據詳見上節。

## 2026-10-23：OpenRPC 歷史案例審核與 Bot 問答接入（待 PR／production 驗收）

- GCC content owner 確認三份來源（GCC 項目頁、Snapshot 提案與 aggregate vote、
  經清理申請證據）、公開摘要及 public-goods assessment 可用於歷史 Bot QA；
  不授權申請評分。提案申請及治理核准額為 25,000 USDC，6 票贊成、
  2 票棄權，金額不變；USDC 只是提案計價單位，不推斷實際轉帳代幣。
- 590 萬 NPM 下載及採用者屬來源自述，未獨立重現；華語開發者連結及
  多語文件屬提案／討論方向，非兩項正式里程碑或已交付成果。M1／M2
  目標日期不證明完成、GCC 驗收、解鎖或撥款，實際狀態維持 unknown。
- 三份來源升為 human-reviewed／approved，僅授權 `bot_qa`；OpenRPC 一案
  升為 `reviewed`。固定回答提供繁中／簡中／英文及來源連結，保留私訊／
  群組純文字路徑。其餘 6 筆案例及所有案例的申請評審仍封閉。

## 2026-10-23：OSKey 訪談進度問答真實驗收

- PR #57 已合併，main 的 Verify release／Deploy app 成功；公開健康與就緒
  端點回 200，operations 無近期事故。owner 提供 19:16 私訊及 19:22 指定
  群組 mention 截圖；兩者均附 2026-10-10 訪談來源、資料庫日期，並清楚標示
  項目方當時只完成概念驗證，沒有推斷 GCC 驗收、安全證明或公開撥款。

## 2026-10-23：OSKey 公開訪談作為有日期的項目進度來源（已驗收）

- GCC content owner 提供已審核、公開的 2026-10-10 訪談。整理成第四份 OSKey
  case-local 來源，記錄硬件自主與 DIY 使用門檻，以及項目方自述 AI 輔助客製
  硬件僅完成概念驗證；模組化、完整流程測試及手冊仍在開發，10 月底目標只是預期。
- 進度回答附訪談日期與來源，明確不把訪談當成獨立安全驗證、GCC 里程碑
  驗收或實際撥款證據。訪談中的安全數字、AI 審計速度及成本估算不作 Bot
  安全指引或已核實產品規格。`disbursed`／`delivery_status` 保持 unknown。
- 訪談指向新的 GitHub 倉庫；先作參考連結，舊 canonical 倉庫待內容 owner
  核對後再決定是否替換。訪談 X 頁在本次整理時未能獨立讀取，來源為 owner
  提供的文章。合併後的真實私訊／群組進度問答已驗收。

## 2026-10-23：OSKey 首案問答語言及撥款措辭修正（已 merge／真實問答驗收）

- 真實 Telegram 回覆顯示固定案例模板把英文敘述與 `owner_confirmed` 等內部狀態直接輸出，雖然提問及欄位標籤是中文。
- 在展示層加入 OSKey 繁中、簡中、英文對應文案；原始英文證據、canonical facts、來源審核及 runtime gate 不變。撥款問題直接回答治理核准 30,000 USD 與實際撥付詳情不公開的界線，不推斷已付或未付。
- 私訊／群組共用同一固定回答，維持純文字及公開來源／資料更新日期；增加語言、狀態碼、來源去重及兩個入口測試。`I18N-001` 仍保留全局語言選擇與其他回覆的工作。
- owner 提供私訊及指定群組的實際 OSKey 總覽／撥款問答截圖，中文正文、30,000 USD、已核准與實際撥付不公開的界線均正確；此驗收不涉及訪談進度回答。

## 2026-10-23：OSKey 歷史案例內容審核（待 PR／production 驗收）

- GCC content owner 核准 OSKey 的 GCC 項目頁、Snapshot proposal／aggregate vote、
  經清理申請證據三份來源，並批准其有來源的歷史描述供 Bot 問答；不授權申請評分。
- owner 確認提案的 `u` 在 Bot 對外資料一律使用 USD 作計價單位，不推斷實際轉帳
  代幣或作幣價換算。Snapshot 投票通過的事實可說明；提案 M0–M3 日程及金額
  仍只屬計劃條款。
- owner 指出 GCC 以 Snapshot proposal 日程及 milestone 作審核、發放依據，
  但 GCC 與 OSKey 之間的實際安排、已撥期數／金額／日期及交易資料現階段不公開。
  canonical `disbursed` 保持 `unknown`，不因通過投票或頁面標籤推定已付款。
- 本 PR 將 OSKey 的三份來源升為 human-reviewed／approved、僅授權 `bot_qa`，
  案例升為 `reviewed`；其餘 7 筆仍不放行。實際輸出、來源連結與 privacy
  projection 須在 PR 測試及合併後 private／group E2E 再驗收。固定案例回答
  使用純文字 Telegram 發送，避免來源類型／狀態中的底線觸發 Markdown 解析錯誤。
- 本地 canonical validator 及完整 24 個測試檔通過；實際 Telegram 驗收與
  Fly main 部署狀態仍須合併後核對。

## 2026-10-22：高校 Builder 問答 Telegram 發送回歸（已修復並驗收）

- PR #52 已於 2026-10-22 merge（`d01490f`）；main 的 Verify release／Deploy app 成功，
  公開 `/healthz`、`/readyz`、`/opsz` 均回 200。這只能證明服務運行，不代表每種
  Telegram 訊息都成功發送。
- owner 在私訊輸入「高校 Builder 2026 怎樣申請？」後收到
  `unhandled_update_error` 管理告警，並由 Fly log 提供原始錯誤：
  `telegram.error.BadRequest: Can't parse entities: can't find end of the entity starting at byte offset 853`。
  相同原句本機可選中高校 `overview` 回答；重建原版 UTF-8 回覆後，附錄 URL 的
  `_` 在 byte 749，尾句開頭 `_` 在 796，末尾 `_` 正在 853。handler 使用 Telegram
  legacy Markdown，導致 URL 與尾句標記錯誤配對、最後標記無法閉合；錯誤位置與
  production log 完全吻合。沒有輸出 token 或用戶資料。
- PR #53（merge `efcdb07`）只將高校固定回答改為純文字發送，移除提醒尾句的
  Markdown 標記；新增繁中原句與 raw URL 的 handler 回歸測試。Actions run
  `39764528579` 的 Verify release／Deploy app 成功。owner 於香港時間 18:43 私訊、
  18:44 在指定群組明確 mention Bot，兩次均收到含申請表及附錄連結的完整回覆；
  群組回覆引用原問題。兩次測試後公開 `/readyz`、`/opsz` 均為 200，
  `recent_incident: false`。`UNIVERSITY-2026-FACT-001` 已完成；外部來源差異
  仍由 `UNIVERSITY-2026-SOURCE-001` 跟進。回答中申請網址重複顯示屬非阻塞排版問題。

## 2026-10-22：高校 Builder 計劃 2026 核准與來源差異（已 merge；E2E 已完成）

- GCC content owner 確認提供的宣傳稿及附錄已核准供 Bot 公開問答；高校 Builder 2026
  與 2025 高校 Web3 興趣小組、ETH City、Cohort 4 公共基金分開。現行正式申請在
  外部 survey 表格進行，Bot 不收集申請人或執行人身份資料。
- owner 明確決定校友聯動每場上限採附錄的 150 USD（表格仍寫 200 USD），日常運營
  採按年度申請（附錄仍寫按學期）。Bot 只採這兩個核准值，並在相關回答揭示差異；
  表格與附錄的修正另列 `UNIVERSITY-2026-SOURCE-001`，未擅自修改外部來源。
- 建立只含必要事實與 review metadata 的獨立 deterministic projection；附錄 B 的
  快速變動選題、完整 PDF、個人資料均不進 prompt。該計劃的 30/25/20/15/10
  權重不套用至公共基金；時間、里程碑和資助上限不是實際撥款證據。
- 本地 24 個測試檔、PR #52 的 Verify release／label checks 及 main 部署已通過；
  首次真實私訊揭露上列發送回歸，已由 PR #53 修復並完成私訊／群組驗收。

## 2026-10-22：Cohort 4 已核准公告的現行問答修正（待 merge／production 驗證）

- GCC content owner 確認 Cohort 4 宣傳稿已核准對外發布，並以 OPS 三方向及所列日期
  優先於官網仍顯示的舊四類；提供公開 X 公告連結。官網公共基金頁及 Cohort 4 項目表格
  另作交叉核對；X 頁在本環境無法獨立抓取，公告正文以 owner 提供內容為準。
- 新增有來源與 review metadata 的 round-scoped 資料，Bot 以固定回答處理方向、申請期、
  選拔因素、公告時間表及推薦獎勵；2026-10-31 23:59（UTC+8）後不再聲稱申請仍開放。
  官網舊四類與未獲本輪公告支持的舊硬性排除項從一般 prompt 移除，常年開放的專項基金
  維持獨立入口；此輪固定回答不顯示尚未退出的 Bot 內部申請按鈕。
- 公告的 2026-11／12 後續節點只稱為計劃，不作實際結果／撥款證據；歷史捐贈總額
  與報告統計口徑未核對，不新增 Bot 現行累計回答。簡中正文是已批准 baseline，繁中／
  英文只標明 fallback，翻譯留在 `ONBOARDING-I18N-001`／`I18N-001` 跟進。
- 已補日期過期、舊資料路由、評分邊界及缺審核 metadata 時 fail-closed 測試；PR 與
  production 私訊／群組 E2E 待完成，未宣稱已上線。

## 2026-10-22：REPORT-KB-RUNTIME-001 接入經批准的報告問答

- schema 升至 0.3，`runtime.connected: true`；production loader 只投影七個明確 allowlist
  欄位，不讀完整 cleaned extract 或 PDF，不把報告內容注入 AI prompt。匹配問題由
  deterministic link-first 固定回答並附公共 Drive citation，無需 OpenAI 推理。
- 五個原 projection 繼續涵蓋組織歷史、基金方向、項目分類、Builder flight 及歷史治理；
  新增兩年捐贈／類別／里程碑率／地區／營運開支 aggregates，以及 Builder／ETH City／
  高校 Web3 歷史覆蓋兩個 projection。歷史時間線及治理答案補入已核實的重點。
- 依 content owner 2026-10-22 新決定，Builder flight 固定回答 297 份申請、132 支持人次及
  報告所列 50.4% 整體入選率；同時明示報告未交代 50.4% 的分母或算法，不以 297／132
  重算、不當成現行計劃比率，122 維持正文 typo。
- present-tense 政策／申請路由保持 current official sources 優先；簡中／英文沒有擅自翻譯
  固定答案，而是清楚回退至經審核繁中。private／group 共用同一 history selector 並維持原
  access／session 邊界。merge 前完成 validators、focused／full tests 及 diff check；merge 後
  尚需 production E2E 才可把 task 移入 Done。

## 2026-10-20：REPORT-KB-001B 批准首批歷史問答 projection

- GCC content owner 確認 2023–2025 報告清理摘錄為已核實的歷史內容；來源狀態升為
  `human_reviewed`／`approved`，並明確允許作為經批准 projection 的 Bot-QA 證據。
- Builder flight 採用截至報告期「297 份申請、支持 132 人次」；正文 122 記為 typo，年度數字
  亦合計 132。50.4% 因沒有可核對的分母／定義，繼續 `pending_reconciliation`，不得出現在
  approved answer；報告亦沒有證明去重後的獨立受支持人數。
- 建立五個繁中 approved projections：GCC 歷史、過往基金方向、歷史項目分類、Builder flight、
  歷史治理／資助流程。每個 projection 固定 historical-only scope、問題例子、回答、source／
  section references、citation、排除 claim 及 content-owner review metadata。
- schema 升至 0.2；validator 會拒絕 duplicate／unknown／excluded section reference、未批准來源、
  citation mismatch、缺歷史邊界和 50.4% 洩漏。整個 registry 仍 `runtime.connected: false`，
  production Bot 未能讀取；compile、兩個 validators、14 項 focused tests 及完整 21 個測試檔
  通過。接入另列 `REPORT-KB-RUNTIME-001`。

## 2026-10-20：REPORT-KB-001A 建立公開歷史證據層

- 把公開的《2023–2025 GCC 公共物品之路》登記為獨立的組織歷史來源，而不是塞入
  `values.yaml`、onboarding 或冒充一個 canonical project case；保存公共 Drive URL、檔案
  metadata、原 PDF digest、報告／事件期間和逐節頁碼分類。
- 建立經清理的 evidence extract：保留歷史定位、timeline、time-bounded aggregates、歷史
  fund／governance 結構、project catalogue 名稱及 programme context；清楚標示這不是現行
  政策、付款／milestone 證據或完整 PDF transcription。
- Builder flight 頁面的 122 person-times／132 people 衝突及未定義的 50.4% 比率維持
  `pending_reconciliation`，不得進 Bot QA；逐項案例內容仍須另走 canonical case intake。
- 個人照片／證言、捐助人名單、partner current-status claims、QR 及逐項未審核金額／impact
  claim 沒有複製到 Bot extract；公開不代表 QA 必須收集。
- 新增 schema、checksum／storage／period／privacy／use-gate validator、7 項錯誤注入測試及
  CI gate；compile、兩個 validators 及完整 21 個測試檔通過。全部來源仍是 `pending`、
  `evidence_only`，整層 `runtime.connected: false`；下一步
  `REPORT-KB-001B` 需要 content owner 審核後才可設計少量 approved projection。

## 2026-10-11：PGDATA-001 第六步接入 deny-by-default runtime gate

- PR #47 把 schema 0.4 canonical cases 接到 QA runtime，但沒有批准或啟用任何現有案例；
  production dataset 的 eligible case 數仍為 0，frozen `projects.yaml` 行為不變。
- runtime 會獨立重查 public visibility、`reviewed/published` case review、reviewer role／date、
  每份 source 的 approved review／`bot_qa` allowed-use／安全 access level、case-local source
  references、schema 版本及非空摘要；placeholder 或任何 `pending_reconciliation` 均 fail closed。
- prompt projection 改用明確 public allowlist，不帶 private／internal pointers、raw data path、
  local storage URI、checksum、reference-only URL、reviewer identity、application-review retrieval
  text、screening dimensions 或 cautions；redacted evidence 不輸出原始 URL。
- 明確項目名稱可走 deterministic canonical 回覆；其他匹配問題只注入少量 approved records；
  case-backed 回覆附公共來源 URL 和 canonical database 日期，長回覆截斷亦保留 provenance。
- 新增逐案啟用與 rollback 文件；17 項 runtime focused tests、canonical validator、compile、
  完整 20 個測試檔及 diff check 通過。下一步仍須內容 owner 逐案 review，不能以 code readiness
  代替內容批准。

## 2026-10-11：PGDATA-001 第五步完成全量遷移驗收

- PR #46 沒有再改 schema 欄位或案例內容；它為 schema 0.4 的現有 canonical dataset
  建立可由 validator 重算的 `canonical_inventory`。
- 已核對 8 筆 cases、2 條 funding tracks、14 筆 registered snapshots／14 個本地來源檔、
  6 筆 `seed`、2 筆 `draft`、8 條 legacy mappings、55 條 `legacy_only` records，AI-enabled
  case 維持 0；`current_cases_verified` 只代表現有 canonical records 對齊，不代表 63 筆
  legacy records 已全部匯入。
- validator 會在 inventory 與實際資料不同步、canonical database 路徑被改動，或 `data/`
  出現另一份 case-like YAML database 時失敗；reusable single-case template 明確排除。
- canonical validator、34 項 focused knowledge tests、完整 19 個測試檔及 diff check 均通過；
  production 仍使用 frozen `projects.yaml`，沒有改 Bot runtime、內容 review、AI eligibility 或
  reconciliation 狀態。

## 2026-10-11：PGDATA-001 第四步統一案例身份與來源引用

- PR #45 將 canonical database、8 筆現有案例及 reusable template 升至 schema 0.4.0；
  `case_id` 明確成為唯一 canonical identity，原本名稱含糊但實際保存舊 runtime slug 的
  `canonical_project_id` 政名為 `legacy_project_slug`。
- 一般導航／發現連結由 `source_urls` 政名為 `reference_urls`，避免未捕捉的 URL 被誤當成
  可引用證據；所有 factual claim 統一使用 plural `source_snapshot_ids`。
- validator 現在要求每個來源 ID 必須指向同一案例內已登記的 snapshot，拒絕跨案例借用證據、
  重複 legacy slug 及舊 identity／source 欄位；snapshot 本身和單一 evidence pointer 才保留
  `snapshot_id`。
- 反向正規化至 schema 0.3 的逐欄語義比較通過，確認金額、幣別、案例內容、review／source
  review／reconciliation／AI flags 均未改變；沒有新增案例、證據或 Bot runtime 接入。
- canonical validator、37 項 focused knowledge tests、完整 19 個測試檔及 diff check 均通過。

## 2026-10-10：PGDATA-001 第三步統一 schema 0.3 金額模型

- PR #44 將 canonical case database、8 筆現有案例及 reusable template 升至 schema 0.3.0；
  申請額、治理核准額、實付額、總預算、每人上限、資助線金額及 milestone 金額，現在統一使用
  `amount`、`currency`、`status`、`source_snapshot_ids` 和 `notes`。
- 舊 `_usd` 欄位及 funding shared currency 已移除。validator 會拒絕任何層級殘留的 `_usd`
  欄位；數值金額必須同時有原幣別和至少一個來源，`unknown`／`not_applicable` 不可帶數值。
- OSKey、OpenRPC 及其他既有 proposal milestone 金額以原有 USDC／USD 結構化保存，但明確只
  是提案安排，不代表已付款、已驗收或已解鎖；執行結果仍須另有 execution evidence。
- migration ledger 現在鎖定 canonical schema 版本，文件、contributor guide、README 和 TODO
  已同步。沒有新增案例、改動已知金額、review／reconciliation／AI flags、Bot runtime 或部署。
- canonical validator、34 項 focused knowledge tests、完整 19 個測試檔及 diff check 均通過。

## 2026-10-10：PGDATA-001 第二步收緊 public repo evidence 邊界

- PR #43 將 canonical repository profile 固定為：local evidence 只可為 `public`，或已
  `human_reviewed` 且 `approved` 的 `redacted` extract；`internal`／`private` 申請及投票
  pointer 只可留下 status、access level 與不含 URL 的一般 notes。
- validator 現在拒絕 public repo 內的 internal／private local snapshot，也拒絕 non-public
  pointer 帶有 `document_ref`、`snapshot_id`、內容摘要或 URL；template、data pipeline、
  schema 說明及 contributor guide 已同步，避免規則只存在於文件或口頭決定。
- 現有唯一不符合邊界的 ETH Beijing private application 摘要已清空；其詳細申請仍保持
  `expected`，實際文件留在 repo 外，後續缺口繼續由 `project-evidence-todo.md` 跟進。
- canonical case validator、25 項 knowledge validation tests、完整 19 個測試檔及 diff check
  均通過。沒有改 Bot runtime、使用者回覆、schema 版本、案例狀態或 AI-use flag；
  `PGDATA-001` 仍需內容 owner review、QA 欄位定義及 runtime provenance 接入。

## 2026-10-04：PGDATA schema alignment 第一步

- PR #42 修正 reusable case template，使其直接符合現行 schema 0.2.1，並新增 template
  contract test，防止未來 schema 更新後模板再次落後。
- ETH Beijing 2025 的 private application pointer 不再錯指向公開 GCC project page；詳細申請
  仍維持 `expected`，但未捕捉的私有文件不再冒充已有 snapshot。
- 三份 README、schema 說明、database design、legacy catalog 計數及 TODO 已統一為現況：
  8 筆 canonical cases、6 個代表類別、63 筆 legacy records、8 mapped、55 `legacy_only`；
  PGDATA-002 移入 Done，漏合併的 REPO-HISTORY-001 補回 P1。
- 沒有升級 schema、沒有新增案例、沒有改 runtime 或 AI eligibility。case validator、template
  validation、完整 19 個測試檔及 diff check 均通過。

## 2026-09-25：PGDATA-002 收斂 canonical data pipeline

- PR #41 將現有 8 筆 canonical case 全部升至 schema 0.2.1；每份 local evidence 都有
  handling profile、清理狀態、source review 狀態、allowed use、policy version 及以 LF
  正規化的 SHA-256 checksum。所有來源仍是 `pending`／`evidence_only`，沒有開放 Bot／AI。
- `projects.yaml` 繼續作 production runtime compatibility catalog，但以 canonical JSON digest
  鎖定；migration ledger 明確記錄 63 筆 legacy records 中 8 筆已映射、55 筆仍為
  `legacy_only`。新案例只准進 canonical database，舊 schema 只留在 Git history。
- validator 新增 local evidence 存在／checksum／孤立檔、逐票 voter／wallet／錄影存取資料、
  source review／allowed-use、legacy digest／mapping、duplicate legacy amount、無付款證據卻標
  `funded` 等閘門；加入錯誤注入測試。
- 現有 ETH City／高校 Snapshot extract 移除逐票 wallet／ENS、日期及 voting power，改留
  aggregate vote；Wamotopia extract 移除不必要的錄影連結及存取 credential；沒有來源的
  Gitcoin placeholder 文件移除。較早 Git 歷史仍可能保存舊版本，history rewrite 不在本項。
- canonical data 不再保存重複 `amount_usd`／`requested_amount_usd`／`approved_amount_usd`／
  shared `currency`；ETH Beijing 及 Devconnect 在沒有 disbursement 證據時由 `funded` 改為
  `approved`。runtime legacy conversion 改由 structured approved／requested amount 衍生。
- 提供 reusable case template、sanitized application template、清理政策及 human review
  checklist。validator、26 項 knowledge tests、完整 19 個測試檔及 diff check 均通過。

## 2026-09-25：OSKey／OpenRPC 加入 sanitized application evidence

- PR #40 按 GCC owner 決定，在公開 Snapshot 與結構化案例之間加入「經清理的完整申請證據」層；首批
  涵蓋 OSKey 與 OpenRPC 的公共問題、資金用途、deliverables、milestones、可持續性、
  匿名治理風險及項目方回應。
- 不複製 voter／ENS／wallet、逐票日期與 voting power、具名 reviewer attribution、會議或
  錄影密碼、不必要個人履歷、private application 或 internal notes；OpenRPC 的華語開發者
  承諾疑問及 OSKey 的 hardware threat-model／執行能力疑問以匿名 substantive concern 保存。
- 每案新增獨立 `grant_application` snapshot id 及 local evidence file；aggregate vote 與原
  Snapshot proposal extract 繼續分開。提案或討論不會被寫成實際撥款、驗收、解鎖或成果。
- 兩案維持 `draft`、`ai_review_usage.allowed: false`，不接入 Bot QA／評分；content owner
  後續仍需審核 summary、public-goods assessment、links 及 cautions。

## 2026-09-24：schema 0.2 首批匯入 OSKey 與 OpenRPC

- PR #39 首批只加入兩個沒有已知金額衝突的公開 Open Source 案例：OSKey 的 Snapshot
  申請額及 GCC 項目頁均為 30,000；OpenRPC 均為 25,000，且公開金額投票為不調整。
- 每案分別保存 GCC 項目頁及 Snapshot 提案 extract，建立穩定 snapshot id、公開申請
  pointer、vote summary、治理決定事件、原始 USDC 幣別、來源及限制說明；沒有加入私人材料。
- 兩案只證明公開提案及治理決定。實際撥款、milestone 驗收／解鎖及交付狀態繼續為
  `unknown`，官網通用的「部分解鎖／全部解鎖」介面文字不當作執行證據。
- 兩案均為 `draft`、`ai_review_usage.allowed: false`，不會進 Bot QA 或申請評分；須由 GCC
  content owner 審核內容後才可提升狀態。
- 首批亦確認 schema 0.2 的 funding／execution event 分離可用；但 milestone 的舊
  `unlock_amount_usd` 欄位不能忠實表示 USDC，因此留空、在描述保存原值，列作未來 schema
  改版事項，不作貨幣假轉換。

## 2026-09-24：建立 project case schema 0.2 與驗證閘門

- PR #38 將現有六筆 seed 由 schema 0.1 遷移至 0.2，沒有加入新案例，也沒有把案例庫接入
  Bot runtime；新增 `funding_program`／`grant_case`／`placeholder` 分類。
- 申請額、治理核准額和實際付款成為三個獨立、帶原始幣別、來源及狀態的 facts；另保留
  governance decision、disbursement、milestone acceptance／unlock、完成及報告的獨立事件入口。
- 所有現有 seed 暫時 `ai_review_usage.allowed: false`；只有 public 且經人工
  `reviewed`／`published`、並記錄日期與 reviewer role 的案例才可能開放，任何
  `pending_reconciliation` 仍會由跨紀錄驗證器阻止。
- 新 validator 同時執行 JSON Schema Draft 2020-12、case／track／snapshot ID 唯一性、
  track 與來源引用完整性及 AI 安全規則；`Verify release` 會直接執行。遷移亦修正三個未加引號的
  `0x...` Snapshot proposal ID 被 YAML 當成超大型整數的舊問題。
- 本地 validator、`pip check` 及完整 19 個測試檔通過。後續才選 2–3 個沒有已知衝突的
  public cases 作首批匯入；schema migration 不代表內容已獲核實或允許評分。

## 2026-09-20：確認 ETH Beijing 2025 屬於 ETH City 資助線

- GCC owner 明確確認現有 `ETH Beijing 2025` 案例是 ETH City 資助線的項目之一；案例以
  `funding_track_id: gcc-eth-city-2025` 連到既有獨立資助線。
- 這項確認只處理案例歸屬，不把共同 Snapshot 資助池當成個別撥款，也不核實仍有疑問的
  `3000` 金額意義、項目頁日期、實際付款、申請／投票紀錄或成果資料。
- 沒有更改 Bot runtime、回答內容或 AI 評分開關；其餘證據缺口繼續留在
  [`project-evidence-todo.md`](project-evidence-todo.md)。

## 2026-09-16：建立兩條獨立資助線的後續案例入口

- GCC owner 確認 ETH City 與高校 Web3 興趣小組是兩條獨立資助線；現有 2025
  Snapshot 是共同提案來源，並非單一個別受助案例，也不證明實際撥款。
- 兩條線各有固定識別碼；日後每個已核實個別案例以 `funding_track_id` 指向其中一條，
  金額、日期、成果和來源留在該案例，不混合兩個資助池。入口及所需資料見
  [`funding-track-case-intake.md`](funding-track-case-intake.md)。
- ETH Beijing 2025、Devconnect 機票 2025 暫無 owner 可補的詳細資料；不補猜測。
  現有 ETH Beijing 案例不因名稱而自動歸入 ETH City 資助線。
- 共同提案不再標作可供 AI review 使用；本次只建立資料入口及測試，沒有新增個別資助案例、
  改 Bot runtime 或開放 AI 評分。87 項本地回歸測試通過；
  證據、私隱及撥款核對工作仍按 [`docs/todo.md`](todo.md) 跟進。

## 2026-09-15：`GROUP-ACCESS-002` 完成，群組成員可使用私人一般問答

- GCC owner 指出 email verification 收起後，普通私人訊息只餘 welcome，明確決定讓
  `GCC_GROUP_ID` 指定群組的現任 Telegram 成員同時取得私人一般問答能力。
- Production 預查使用 owner 提供的 Telegram user ID，只輸出 membership status；Bot API
  成功從指定群組回傳 `creator`，沒有讀 token、profile、訊息或其他成員資料，證明現有 Bot
  權限可支援 live `getChatMember` 判斷。
- 邊界定為只接受 human `member`／`administrator`／`creator`，每次私人一般訊息即時查核；
  不依賴舊 cache，不永久升級 `gcc_member`。離群、kicked、blocked、Agent、群組未設定或
  Telegram API error 一律 fail closed。
- 私人 membership QA 沿用每日 20 條限制和私人 session；一般問答不開申請按鈕、不進
  application session，也不新增管理能力；既有專用命令治理仍留在 `ACCESS-002`。`/start`、`/privacy`、已暫停的 `/email`／`/verify` 專用路徑
  不變；`/whoami` 將以 live membership 準確反映 QA 資格。
- PR #33 已 merge（`7df1325f3c4d0972a00e02874d41ba732abaf2d5`）；Actions run
  `34895178387` 完整測試及 Fly deploy 成功，production machine v65、Fly check passing。
- GCC owner 真實私訊 `/whoami` 得到 `qa: yes`；私人一般問題正常回答，資助問題使用官方
  link-first 回覆且沒有申請按鈕。指定群組英文 explicit mention 亦正常回覆。互動後
  `/readyz`、`/opsz` 均為 HTTP 200，webhook pending `0`，沒有 recent incident。
- 群組英文問題的正文為英文，但固定例會提醒依 Telegram locale 顯示中文；不影響本項
  存取、session 或安全驗收，已另列低優先、非阻塞 `I18N-001`，不在收尾 PR 順手改行為。
- `GROUP-ACCESS-002` 已移入 Done；`PRIV-001C` 至 `PRIV-001H` 沒有因此自動開始。驗收及
  rollback 邊界見 [`group-member-private-qa.md`](group-member-private-qa.md)。

## 2026-09-14：`ACCESS-001` 完成，email verification 已收起

- GCC owner 在 `PRIV-001B` production 驗收後明確決定先收起整個 email verification；
  這次只停止入口及新資料處理，不刪 schema、implementation 或任何 production／backup
  歷史資料，也不自動開始 `PRIV-001C` 至 `PRIV-001H`。
- 動手前以唯讀 aggregate 查核 production：`users=2`、已驗證用戶 `0`、已驗證用戶的
  private messages `0`、已驗證用戶的 application drafts `0`、pending email challenges
  `0`；沒有讀取身份、email、訊息或申請內容。因此無須為現行已驗證用戶設過渡路徑。
- 實作邊界定為：公開 onboarding／README／設定範例移除 email 入口；legacy `/email`、
  `/verify` 只回三語暫停訊息，且不讀指令參數、不建立 user／challenge、不呼叫 SMTP；
  `/whoami` 不再顯示 email 欄位。群組 mention-only QA、`/privacy` 及既有 session 隔離
  不變。
- SQLite email 欄位、challenge table、persistence 及 sender 程式暫時保留為 dormant
  compatibility surface，避免在 retention／deletion 政策前破壞歷史資料；後續由
  `PRIV-001D/F/G` 決定 legacy data 的保存、清理及用戶權利流程。
- PR #31 已 merge（`5f0ae989242c1a9b4276732412cbde9a9a80149a`）；Actions run
  `34787021266` 完整測試及部署成功，production machine v63、四項 readiness passing。
  GCC owner 真實驗收 `/start`、`/email`、`/verify` 均符合預期。
- 首次真實 `/whoami` 暴露本輪移除 `email_verified` 行後留下奇數 Markdown underscore，
  Telegram 以 HTTP 400 拒絕訊息並觸發 `unhandled_update_error` 告警。PR #32 隨即改用純文字
  並加入回歸測試；merge `efe2ddb5efbb6277e1a255870b1d2bd03cbebb6e`、Actions run
  `34790480003` 成功部署 production v64，owner 重測得到正確 identity／`qa: no`，沒有 email
  或新告警。這項真實失敗及修復均保留在完成證據，不以原本綠燈測試掩蓋。
- 驗收後再次唯讀查核，aggregate 與變更前相同：`users=2`、verified users `0`、pending
  email challenges `0`、verified private messages `0`、verified application drafts `0`；
  `/email`／`/verify` 沒有新增驗證資料。沒有讀 identity、email、訊息或 draft 內容。
- 群組路徑沒有被本項修改，production container 的 email／privacy／group routing tests
  通過；schema、legacy data、volume、snapshots 亦沒有刪改。Container 缺少可直接核對的
  `GH_SHA` 是既有 release traceability 缺口，留在 `RELEASE-001`，不虛構已核對。
- `ACCESS-001` 已移入 Done；legacy data 仍由 `PRIV-001D/F/G` 跟進。詳細行為及回復邊界
  見 [`email-verification-shelving.md`](email-verification-shelving.md)。

## 2026-09-14：`PRIV-001B` 最低限度資料告知完成

- GCC owner 在 `PRIV-001A` 完成後明確選定 `PRIV-001B` 為下一項；這項授權不自動延伸
  至 `PRIV-001C` 至 `PRIV-001H`。
- 依已核實的 data map 建立繁中、簡中及英文 current-state notice，涵蓋實際處理資料、
  Telegram／Fly.io／OpenAI／SMTP／管理員 Telegram 接收、現況保存缺口及 GCC 官方
  contact 頁；不宣稱尚未批准的法律基礎、controller、保存日數或資料要求程序。
- 私訊 `/privacy` 不要求 email、member 或 QA access；指定 GCC 群組只回應 explicit
  mention 的 privacy request。兩條路徑均不建立 Bot SQLite user／session／message row，
  也不消耗每日限額。`/start` 及三份 README 提供入口。
- [`docs/privacy-notice.md`](privacy-notice.md) 定義文案必備事實、語言 fallback、變更觸發、
  技術 owner、production smoke test 及 rollback。技術 owner 沿用 GCC bot operator；這不
  等同指定法律 data controller 或正式 privacy contact，後者仍由 `PRIV-001H` 決定。
- PR #29 已 merge（`74d39f09a3f6d3288af590d7b84e65097cf90b4c`）；Actions run
  `34760585478` 的完整測試及 Fly deploy 成功。Production v61 的 `GH_SHA` 與 merge
  commit 相符，NRT machine started、encrypted `/data` volume 保持掛載，application、
  webhook、database 及 Telegram readiness 全部 passing。
- Production container 內六項 notice tests 及群組 non-persistence routing test 全部通過；
  GCC owner 隨後在真實 Telegram 確認私訊 `/privacy` 及指定群組 explicit-mention
  `/privacy` 均正常。`PRIV-001B` 已移入 Done；`PRIV-001C` 至 `PRIV-001H` 沒有因此開始。

## 2026-09-13：`PRIV-001` 拆分並開始現況資料盤點

- 原本把資料盤點、用戶告知、對話／身份／申請保存政策、自動清理、匯出／刪除、
  backups／logs／第三方和 production 存取放在一起的 `PRIV-001` 太大，現拆為
  `PRIV-001A` 至 `PRIV-001H`，各自有獨立出口條件。
- 本輪只批准 `PRIV-001A`。B–H 的排列仍待 GCC owner 看完盤點後重新確認，不因列入
  TODO 而自動授權下一項工作。
- `PRIV-001A` 以 main `d4be4206b1113146b4d6aa49c802a6030917c9c2` 為基準，建立
  [`docs/privacy-data-map.md`](privacy-data-map.md)，盤點六個 SQLite tables、重複 session
  storage、Telegram／OpenAI／SMTP／Fly／GitHub 接收、logs、管理員通知、volume／snapshot／
  manual backup 及 public repository content。
- 核對 production 時只讀取 secret 名稱及非敏感 metadata，沒有讀 secret value、SQLite
  row、Telegram 對話或管理員 chat，也沒有更改 runtime／Fly／用戶資料。Production secret
  名稱目前沒有 SMTP 或 `EMAIL_VERIFICATION_SECRET`，所以 email path 現時 fail closed；
  這不代表 database 沒有歷史 email。
- 關鍵發現：30 分鐘只令舊 session 不再被選取，最近 20 條只限制 AI context；兩者均不會
  刪除 `sessions.messages_json` 或獨立 `messages` rows。現行申請 draft 完成後仍在 session，
  並另有管理員 Telegram notification 副本。
- 這次只建立 verified current-state inventory 及重整 TODO，沒有新增 privacy notice、
  retention 承諾、cleanup、export／delete 或 access policy。PR #27 已 merge
  （`7148b17012fd3fa4593bd93ad1a2063e989a0fc2`）；Actions run `34753531218` 的完整
  測試及 Fly deploy 成功。Production v59 的 `GH_SHA` 與 merge commit 相符，NRT machine
  started、encrypted `/data` volume 保持掛載且 readiness passing，故 `PRIV-001A` 已移入
  Done；其後 GCC owner 已另行選定 B，C–H 仍待逐項排序及授權。

## 2026-09-12：採用 trunk-based，長期 `dev` branch 已移除

- GCC 決定現階段採用 `main` 為唯一長期 release branch；每項工作由最新 `main` 建立
  短期 `feat/`、`fix/`、`docs/` 或 `chore/` branch，經 PR、required checks 及適用的
  review 後合併到 `main`，再由既有 workflow 部署 production。
- 決策前核對顯示 `dev` 比 `main` 落後 33 commits、沒有任何只存在於 `dev` 的 commit，
  亦沒有以 `dev` 為來源或目標的 open PR。PR #25 先把三份 README、`CONTRIBUTING.md`
  及 label sync workflow 改為 trunk-based；`Verify release` 及 main Actions run
  `34685910481` 的完整測試／Fly deploy 均成功。
- PR #25 合併後再次核對：default branch 是 `main`；`dev` 落後 35 commits、仍為 0 個
  獨有 commit，且沒有 open PR。其 remote ref 隨後刪除，`ls-remote` 查詢為空，GitHub
  branch API 回傳預期 404；沒有刪除任何獨有程式碼或本機工作分支。
- 日後若建立真正 staging／integration 需要，可從當時的 `main` 重新建立 `dev`；必須先
  配置 ruleset、完整 PR gate、owner 及 promotion 規則，才接受 contributor 變更。
- 這項只落實 branch model 決定；敏感路徑 CODEOWNERS、選擇性非作者批准、AI Agent
  onboarding、backup operator 訓練及最小權限仍由 `REPO-GOV-001` 後續完成。

## 2026-09-12：拆分 release tooling、rollback 演練與 contributor governance

- Repository 最近新增三位 collaborators；電郵功能亦由其中一位 contributor 提交，
  而非由 `Swiftevo` 單獨開發。預期往後會有多人增減功能，因此 release 流程除了技術
  gate，也需要明確的 ownership、review、merge、hotfix 及權限邊界。
- 多人協作不自動代表必須採用 `dev`。目前 `main` 有 required PR／`Verify release` 及
  no-bypass ruleset，但 required approval count 為 0；`dev` 存在卻沒有 ruleset，PR
  targeting `dev` 也不會執行 release gate。是否採 trunk-based、保留真正 integration
  branch、要求獨立 approval，以及是否設 CODEOWNERS，集中交由新項目
  `REPO-GOV-001` 決定和落實，列為最高的 P2 工作。
- `REPO-GOV-001` 同時必須補回跨 AI Agent onboarding：建立單一 canonical
  `docs/ai-agent-guide.md`，涵蓋開工前必讀順序、scope／TODO 約束、架構邊界、敏感資料、
  production 操作授權、事實來源、完整測試及完成記錄；再按實際使用工具提供薄入口檔
  （例如根目錄 `AGENTS.md`、`CLAUDE.md` 或 `.github/copilot-instructions.md`），只引用
  canonical guide，避免多份規則漂移。另以 PR template 要求 scope、測試、私隱／資料、
  production 驗收及 rollback 說明。
- `RELEASE-001` 收窄為已確認的 supply-chain／reproducibility 修復：把所有 GitHub
  Actions 及 Fly deployment tooling 從可浮動 tag／`master` 鎖到不可變版本，建立受
  review 的更新政策，並驗證 main release 可追溯至同一 tested commit。它不再以未完成
  的 branch-model 決策或 rollback 演練作為同一 PR 的出口條件。
- 實際 image rollback rehearsal 拆為 `RELEASE-DRILL-001`：先在不使用 production
  Telegram token、production SQLite volume 或真實用戶流量的隔離環境完成向前／向後
  切換；任何 production drill 必須另有 maintenance window 及授權。這項列為 P2，
  依賴 `RELEASE-001`、既有 OPS runbook 及 DATA restore 邊界。
- 這次只調整 scope 與 canonical TODO，沒有更改 GitHub permissions／rulesets、workflow、
  Fly、runtime 或 production data。在 `REPO-GOV-001` 完成前，現有 protected-main gate
  繼續生效，但不能把「有 PR」等同「已有獨立人類批准」。

## 2026-09-12：`OPS-001` production 健康檢查、告警與 runbook 完成

- 公開 ingress 現提供三個不含敏感資料的 operational endpoints：`/healthz` 只反映
  process liveness；`/readyz` 檢查 application、webhook、Telegram 初始化及 SQLite
  schema／write-lock readiness；`/opsz` 再涵蓋 Telegram webhook、積壓量及近期 incident。
  DB probe 在背景定時執行並由 endpoint 讀取 cache，避免公網請求直接放大 DB 負載。
- Telegram webhook handler 移到 `127.0.0.1:8081`，由 `0.0.0.0:8080` 的薄 ingress
  只代理 `/webhook`；secret header 驗證仍由 Telegram application handler 執行。
- machine／DB readiness 由 Fly 每 15 秒檢查；Telegram webhook error／backlog 及
  admin notification failure 會發送不含用戶內容的去重 admin 告警。main deploy failure
  及外部 `/opsz` 失敗會開立單一 durable GitHub issue，恢復後自動關閉。
- 新增 operations runbook，記錄 owner、endpoint contract、告警矩陣、incident triage、
  webhook／DB 處理、image rollback 及季度演練要求。PR #22 已合併至 main（merge
  `389322c`）；Actions run `34651675306` 的 compile、完整測試及 Fly deploy 均成功。
- Production release v54／machine `7813de2bdd3638` 在 `nrt` 為 started，image label
  `GH_SHA=389322ccbf619c75a4ddff9c6f1f783914be9ed5`，`/data` encrypted volume 仍掛載，
  Fly `/readyz` check 為 passing。公開 `/healthz`、`/readyz`、`/opsz` 均回 200；
  `/webhook` GET 為 405，缺少 secret 的 POST 為 403。
- Telegram `getWebhookInfo` 指向 production host、pending updates 為 0、無 last error；
  手動 workflow_dispatch 的 Production Readiness Monitor run `34656207494` 成功，沒有
  open incident issue。驗收沒有向真實群組發訊息、注入假 update 或故意製造 outage；
  故障分支由自動測試覆蓋，首次季度演練仍須按 runbook 執行及留下證據。

## 2026-09-12：正式申請改用外置表格，降低 `APP-001` 優先級

- GCC 決定正式申請由外置表格收集，不再優先建設 Bot 內的 application database、
  status model、通知重試及提交追蹤系統。
- `APP-001` 降為 P2 scope-reduction：其後只需把 Bot 申請入口清楚導向官方外置表格，
  移除本機四步收集、管理員通知及舊百分制的正式提交暗示；現存資料的保留／刪除由
  `PRIV-001E` 決定。
- `REVIEW-001` 相應收窄為移除 Bot 的假精確評分，而不是建立新的申請決策系統。
- 下一個優先項改為 `OPS-001`，其後依次為私隱、管理身份生命週期、release 治理及
  移除舊評分。

## 2026-09-12：`QA-FACT-001` 官方事實邊界完成

- 資助／評審流程、公開準則、評選時間、正式評分、來源追問，以及
  Snapshot 決定與實際執行，現先經繁／簡／英 deterministic link-first 路由；這些
  高風險答案不再交由語言模型推斷。
- 公開流程只引用 GCC 官網已核實內容；明確說明官網沒有公布 40/30/20/10 權重、
  70/40 門檻或各階段分別需時。公共基金與專項基金不再混為同一套細節。
- 一般 QA system prompt 已移除舊百分制。現有 application heuristic 暫時只供管理員
  初步整理，通知明確標成「非 GCC 正式評分」；完整 evidence triage 仍由
  `REVIEW-001` 處理。
- Snapshot 簽署／投票不再被描述成實際撥款、milestone 驗收或款項解鎖；未核實
  執行狀態保留為 unknown，交由 `GRANT-RECON-001` 核對。
- PR #20 合併至 main（merge `96ca785`）。PR `Verify release` 及 main Actions run
  `34644006225` 的 compile、13 個完整 test files 與 Fly deploy 全部成功。
- Production release v52／machine `7813de2bdd3638` 在 `nrt` 為 started；image label
  `GH_SHA=96ca785e399bd442127f084126efd368c8534e3f`。啟動 logs 顯示 database
  `/data/gcc_agent.db`、webhook `0.0.0.0:8080`、Telegram `getMe`／`setWebhook` 均正常。
- v52 容器內唯讀 smoke probe 確認六類代表問法命中預期 fact route，官方連結及
  unknown 邊界正確；Telegram webhook 指向 production host、pending updates 為 0、
  無 last error。驗證沒有向真實群組發訊息或注入假 update。

## 2026-09-11：`TEST-001` 完整跨平台 release gate 完成

- 新增唯一完整測試入口 `python -m tests`，自動找出所有 test files，並把舊 executable
  suites 與 unittest modules 放在獨立 processes 執行；由此隔離各測試的 SQLite 路徑、
  environment mutation 及殘留 connection。
- Runner 強制 UTF-8，修正 Windows CP950 無法輸出測試符號而中止的問題；
  `tests/telegram` 改為 `tests/telegram_bot`，不再遮蔽安裝的 Telegram package。
- Windows 完整 suite 連續兩次通過；舊 discovery 亦由 6 個 import errors 變成 33 tests
  全過。Linux GitHub Actions 的 `Verify release` 執行完整 command 並成功。
- Pull requests targeting `main` 現在先通過相同 gate；Fly deploy 只在已測試的 main push
  執行，PR event 會明確 skip deployment。
- `Project main` ruleset 已 active：target default branch、無 bypass、禁止 delete／force
  push、必須經 PR、解決 review threads、branch up to date，並要求 GitHub Actions 的
  `Verify release`。
- PR #18 因 stacked base 已先合併，只進入中間分支；PR #19 將相同兩個 commits 正式
  合併至 main（merge `38b747b`）。Actions run `34514061374` 的 test 及 Fly deploy
  成功；production machine `7813de2bdd3638` 更新至 v51，在 `nrt` 為 started，webhook
  `0.0.0.0:8080`、database `/data/gcc_agent.db`、Telegram `getMe`／`setWebhook` 均正常。
- Actions 顯示 Node.js 20 deprecation warning，但由 GitHub 強制以 Node 24 成功執行；
  workflow action version／更新政策仍由 `RELEASE-001` 跟進。

## 2026-09-11：隔離 Snapshot／實際執行衝突，凍結新功能

- GCC 確認：Snapshot 簽署與真實資助執行、milestone 驗收／解鎖可能有出入，現正由
  專人跟進核對。往後資料模型及內容必須把 governance decision、actual disbursement、
  milestone acceptance 和 unlock 分開，不可由簽署結果推定實際執行。
- 未完成核對的金額、付款和 milestone claim 保留所有來源，標成
  `unknown`／`pending_reconciliation`，不進 bot 事實回答、案例比較或申請 review；
  相關工作集中到 `GRANT-RECON-001`，不阻塞其他非衝突內容及可靠性修復。
- 本輪 bot 實測顯示「GCC 評審流程」回答把 repository 內部 40/30/20/10 權重及
  70/40 門檻表述成正式政策，亦沒有準確交代盡調、投委決策與 milestone 管理。
  這是現有 QA 的 correctness bug，不是新增內容需求，新增 `QA-FACT-001` 優先修復。
- 現階段 scope freeze：除資助項目資料整理及申請評審修復外，不增加產品能力。
  順序先處理完整測試入口、QA 事實邊界、申請持久化／通知、假精確評分、私隱、
  health／告警、管理命令及 release gate；metrics、案例擴量及 semantic search 留後。
- 電郵驗證按先前決定繼續暫緩；其後應由 GCC 明確選擇完成、收窄或移除，不讓
  一個不可用的既有入口長期停留在模糊狀態。
- 這次只重整 canonical TODO、evidence 子清單及資料設計原則，沒有改動 runtime、
  production data 或 Fly 設定。

## 2026-09-10：`DATA-001` SQLite 備份與還原閉環完成

- Production volume `vol_vde858w7nwx75564` 的 scheduled snapshots 已實際產生：
  盤點時最近兩日有 3 個 `created` snapshots；設定顯示 scheduled snapshots 為 true。
- 每日 snapshot retention 已由 5 日提高至 14 日；production machine、volume mount
  和 DB 內容沒有因此重啟或改動。
- 第一輪從當日較早的 automatic snapshot `vs_ZywDkqVwkgYszlxYjN8k77P` 建立隔離
  volume；DB `integrity_check=ok`、外鍵違規 0、migration 1–4 齊全，但 users／sessions／
  messages 為 0／0／0。同期 production 唯讀檢查為 1／1／6，實證每日 snapshot 最多
  可落後約 24 小時，不能當作即時複本。
- 隨後建立 on-demand snapshot `vs_7q940ZM90DyT9QKjyGbgwRk`；從它建立位於不同
  zone 的獨立 restore volume，並以不啟動 bot 或 HTTP service 的一次性 machine
  `83d105ec746ed8` 驗證。結果為 `integrity_check=ok`、外鍵違規 0、migration 1–4、
  users／sessions／messages 1／1／6，與 snapshot 前 production 計數一致；machine
  exit code 0 並自動銷毀。
- 兩個演練 restore volumes 均在核對未 attached 後刪除；production volume 未被替換。
- 已建立 `gcc_agent.ops.sqlite_backup`：以 SQLite online backup API 建立一致副本，
  驗證完整性／外鍵／必要 tables／migration，並輸出不含實際個人資料的 SHA-256、
  row counts 和 manifest。Windows 首輪測試發現 connection 未明確 close 會鎖檔，
  修正後相關測試全數通過。
- Runbook 訂明 owner 為 GCC bot operator（目前 `Swiftevo`）、RPO 24 小時、RTO 2 小時、
  migration 前 on-demand snapshot、每季 restore drill，以及 rollback／清理界線。
- 離站備份評估結論：只用 Fly snapshots 仍有同 account／平台風險；建議獨立
  S3-compatible storage、上傳前加密、14 個 daily 加 3 個 monthly。正式啟用仍待
  GCC 指定 storage account owner 及 `PRIV-001H` 確定含個人資料備份的保留／刪除政策。
- PR #15 已 merge（`15932a4`）；GitHub Actions run `34418412224` 的 compile、既有
  regression suites、新增 SQLite backup tests 及 Fly deploy 全部成功。
- Production machine `7813de2bdd3638` 已更新至 version 48，原 `nrt` volume 保持掛載；
  新 image 內的 `sqlite_backup verify` 直接檢查 `/data/gcc_agent.db` 成功：
  `integrity_check=ok`、外鍵違規 0、migration 1–4。部署後 bot 繼續成功處理 Telegram
  和 OpenAI 回覆，logs 沒有新 traceback，token 保持 redacted。
- 驗收完成後 `DATA-001` 移入 Done。現存 snapshots 在 retention 更新前建立，仍顯示
  5 日；volume 現行設定為 14 日，下一個 scheduled snapshot 應再核對其個別 retention。
  離站 object storage 未啟用的風險保留至 `PRIV-001H` 和 storage owner 決定。

## 2026-09-10：`GROUP-ACCESS-001` production 驗收完成

- PR #13 已 merge（`f60825e`）；GitHub Actions run `34169493168` 的 verify 和
  Fly deploy 均成功。
- Production `GCC_GROUP_ID` 已由舊測試群組更新為 GCC 2026H2 內部工作群組
  `-1003962128595`；`GROUP_QA_ENABLED=true`。
- Machine `7813de2bdd3638` 在 `nrt` 為 `started`／host `ok`；重啟後 `getMe`、
  `setWebhook` 均為 200。Webhook pending updates 為 0，沒有 last error。
- 未驗證 email、`access_level=regular` 的真實群組用戶 mention bot 後，成功取得
  GCC about 的 link-first 回覆；沒有 email gate 或申請按鈕。
- SQLite 建立一個 `scope_type=group`、正確 group ID、`mode=general` 的 session；
  一問一答同時產生 2 條 context 及 2 條 message records。儲存內容已移除 bot mention，
  application draft 為空，沒有建立或觸碰 private session。
- Production logs 記錄 `link served type=about`，沒有新 error／traceback。由此確認
  mention-only、免 email、窄權限及 session 隔離閉環均成立，任務移到 Done。

## 2026-09-08：關閉 Telegram 安全缺口及確定群組 QA 路徑

### Production 安全驗證

- PR #12（merge `4760b24`）已把長隨機 `WEBHOOK_SECRET_TOKEN` 同時傳給
  Telegram `setWebhook` 和本機 webhook server。
- 缺少或錯誤 `X-Telegram-Bot-Api-Secret-Token` 的 POST 會被拒絕；正確 header
  能到達 Telegram update parser。
- 曾在歷史 logs 出現的 bot token 已由 BotFather revoke；新 token 只經 Fly secret
  更新。Machine `7813de2bdd3638` version 44 在 `nrt` 正常啟動。
- 新 token 的 `getMe` 和 `setWebhook` 均回傳 200；webhook URL 正確，pending updates
  為 0，沒有 last error，logs 只顯示 `bot[REDACTED]`。
- Fly CLI 的 DNS warning 來自操作端向 `8.8.8.8` 查詢逾時；production webhook
  實際可達且 Telegram 狀態正常。

### 群組存取產品決定

- 電郵驗證暫時不作為指定 GCC 群組一般問答的先決條件；它繼續保護私訊問答、
  申請和成員級功能。
- 群組能力是 request-scoped `group_qa`，不會寫入或升級用戶的 `access_level`，
  亦不會偽造 email 驗證狀態。
- 只有 `GCC_GROUP_ID` 指定群組內的明確 bot mention 才處理；其他群組及未 mention
  訊息保持靜默。群組只開一般 QA，不開申請、callback 或管理功能。
- Private、group、user 及 Telegram topic 的 session 必須隔離，避免私訊歷史或
  申請草稿進入公開群組回答。
- Block list 和每日 20 條限制繼續適用。`GROUP_QA_ENABLED` 是 rollout／rollback
  開關；`fly.toml` 的 release 設定會啟用它，但只有 merge、deploy 和群組 E2E
  完成後才可把 `GROUP-ACCESS-001` 移到 Done。

## 2026-09-07：由零開始的全系統重新審視

### 審視範圍與基線

- Repository：`main`，PR #10 merge commit `e1e4a63`。
- Production：Fly.io app `gcc-public-goods-bot`。
- 檢查面向：產品閉環、身份與安全、Telegram 體驗、申請流程、AI 預審、
  public-goods 資料、內容證據、測試、部署、資料保存及維運。
- 原則：以實際程式碼、production 設定、CI 和 HTTP 行為為準；README 的描述
  不當作功能已可用的證據。

### 總結

Bot 已有清楚的模組化基礎：default-deny 身份守門、三語介面、link-first 問答、
四步申請收集、確定性預審、管理員通知，以及結構化 public-goods 案例資料。
Fly webhook／資料卷事故亦已修復。

目前最大的產品阻塞不是「缺少更多功能」，而是已承諾的核心閉環尚未全部在
production 成立：電郵驗證沒有寄送設定，普通用戶因此無法成為可使用問答／申請的
成員；申請完成後也沒有獨立、耐久、可追蹤的申請紀錄。安全方面仍需輪替曾出現在
歷史 logs 的 Telegram token，並為 webhook 加上來源驗證。

### 產品檢查

| 範圍 | 已有能力 | 已核實缺口 |
|---|---|---|
| Onboarding／身份 | human/agent 與 regular/gcc_member 分開；未授權預設拒絕；有 `/email`、`/verify`、`/whoami`、`/grant` | Production 沒有 SMTP／verification secret；歡迎訊息要求所有人驗證，但只有 Telegram GCC 群成員才會升級，資格與下一步不夠清楚 |
| 問答 | 官網連結優先；其餘問題使用 OpenAI；三語回應；每日限額 | 連結為硬編碼，缺少定期失效檢查；沒有一組產品級回答品質／幻覺回歸評估 |
| 申請 | 四步收集項目名稱、基金、連結、摘要；產生預審分數並通知管理員 | 沒有 `applications` 主表、狀態或 stable ID；通知失敗仍向申請人顯示「已收到」；連結與 Markdown 輸入未完整驗證／轉義；統計以 session draft 推算，不可靠 |
| 管理 | `/status`、`/update_values` 可用；身份授權會再次檢查群組身份 | Router 宣告 `/block`、`/unblock`，handler 沒有實作；缺少可稽核的管理操作紀錄與身份撤銷流程 |
| 群組 | 只處理指定 GCC 群內明確 mention bot 的訊息 | 尚未有群組噪音、重複回覆、權限及 rate-limit 的端到端測試 |

### 技術與維運檢查

| 範圍 | 狀態 | 判斷 |
|---|---|---|
| Fly webhook | `WEBHOOK_LISTEN` 預設 `0.0.0.0`，傳給 `run_webhook()`；public `/webhook` 可由 Fly proxy 到達 | 已解決 |
| SQLite persistence | app 與 `gcc_agent_data` volume 同在 `nrt`；`/data/gcc_agent.db`；單一 writer machine | 已解決，但仍需 restore drill |
| Availability | 一部 machine、`min_machines_running = 1` | 避免 webhook cold start；接受單機／單區故障風險及常駐成本 |
| Logging | 已能遮罩 URL object 中的 Telegram token，production 抽查沒有 raw token | 新洩漏已堵塞；舊 token 仍必須輪替 |
| CI/CD | main push 先執行 compile、舊 regression suites 及 token-redaction test，再部署；deploy 有 concurrency lock | CI 只覆蓋部分 tests；README 的完整 discovery 指令在 Windows 仍有 import／temp SQLite 清理問題 |
| Health／monitoring | Fly smoke check 能確認 machine 進入 good state | 沒有專用 health/readiness endpoint、外部告警、錯誤率或通知失敗告警 |
| Backup | Fly volume 已啟用 scheduled snapshots，retention 為 5 | 尚未驗證 snapshot 產生、還原步驟、RPO/RTO 或離站備份 |

### Security 與資料治理檢查

- 歷史 Fly logs 曾包含完整 Telegram bot token。程式已修正 log redaction，但已出現過的
  token 不能靠遮罩補救，必須由 BotFather revoke／重發並更新 Fly secret。
- Webhook 現時依賴難以猜測的 Telegram update 內容，沒有使用 Telegram
  `secret_token`／`X-Telegram-Bot-Api-Secret-Token` 驗證來源。
- Email code 使用 HMAC、有效期和最多五次嘗試，方向正確；但沒有 resend cooldown、
  每日寄送上限或明確的合資格 domain／群組政策。
- SQLite 保存 Telegram identity、email、對話全文與申請草稿；尚未訂明告知、保留期、
  刪除／匯出流程及誰可存取。
- 管理員通知將申請人名稱、Telegram ID、摘要及提案連結傳至指定 chat；需要把這條
  資料流寫進 privacy／operations 文件。

### Public-goods 與內容檢查

已有的公共基礎建設方向是合理的：

- `values.yaml` 保存使命、資助方向、拒絕準則及評分權重。
- `projects.yaml` 是目前 bot 使用的舊知識來源。
- `data/project-case-seeds.yaml`、JSON Schema 和 source snapshots 開始把事實、來源、
  私隱等級與 AI 可用範圍分開。
- 六個 seed cases 已覆蓋不同資助類型，並保留不確定性，而非補寫猜測內容。

主要缺口：

- Runtime 問答與 `pre_screen()` 仍主要讀取 `projects.yaml`；結構化 case database 尚未
  真正成為可重用的公共資料層。
- 現行預審以關鍵詞、字數及固定加·判斷計分塊進行，容易被措辭操控；分數看似精確，
  但未經歷史決策或人工 rubric 校準。
- 資料庫級 license、貢獻／更正流程、版本與 provenance policy 尚未定案。
- ETH City、ETH Beijing、Devconnect 等案例仍有來源、結果和私隱邊界待補；詳見
  [`docs/project-evidence-todo.md`](project-evidence-todo.md)。

### Production 快照

截至 2026-09-07（Asia/Hong_Kong）：

- Machine：`7813de2bdd3638`，version 41，`nrt`，`started`，host `ok`。
- Volume：`vol_vde858w7nwx75564`／`gcc_agent_data`，1 GB encrypted，已附加。
- GitHub Actions run `34065609326`：`Verify release` 與 `Deploy app` 均成功。
- Logs：`listen=0.0.0.0 port=8080`、application started、database path 正確、沒有 raw token。
- HTTP：`/` 回傳 404（沒有 homepage route）；`/webhook` 對 GET 回傳 405（只接受 POST）。
- 已部署 secrets 只有：`ADMIN_NOTIFY_ID`、`ADMIN_USER_ID`、`BOT_TOKEN`、
  `GCC_GROUP_ID`、`OPENAI_API_KEY`、`WEBHOOK_URL`。SMTP、email verification 及 webhook
  secret 尚未設定。

### 來源與責任追蹤

- PR #2 `Refactor bot architecture and establish identity foundation`：由
  `China-Chris` 提出，2026-08-28 merge；加入目前的身份／電郵驗證基礎。
- PR #8 `Release dev updates to main`：由 `Swiftevo` 提出，將 dev 更新帶到 main。
- PR #10 `fix: make Fly deployment persistent and single-instance`：由 `Swiftevo` 提出，
  2026-09-07（香港時間）merge；修復 Fly listen host、volume、單機部署、CI gate 與 token
  redaction。

### 已完成決策

- SQLite 階段只運行一部 writer machine，不製造沒有同步機制的假高可用。
- Production 與現有 volume 統一放在 `nrt`。
- Webhook machine 保持常駐，優先可靠性而非 scale-to-zero 成本節省。
- 每次 production deploy 前至少執行現有 release regression 與安全 smoke test。
- 新工作按 [`docs/todo.md`](todo.md) 的單一順序處理；同一時間只開一個 active item。
