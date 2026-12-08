<div align="center">

<img src="docs/assets/banner.jpg" alt="GCC Telegram AI 助手" width="100%">

# GCC Telegram AI 助手

面向公共物品的 Telegram AI 助手：回答問題，並引導申請者使用 GCC 官網表格。

[![Telegram](https://img.shields.io/badge/Telegram-@GCCpublicgoods__bot-2CA5E0?logo=telegram&logoColor=white)](https://t.me/GCCpublicgoods_bot)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Website](https://img.shields.io/badge/Website-gccofficial.org-1a1a1a)](https://www.gccofficial.org)
[![Contributing](https://img.shields.io/badge/Contributing-guide-orange.svg)](CONTRIBUTING.md)

[简体中文](README.md) · **繁體中文** · [English](README.en.md)

[貢獻指南](CONTRIBUTING.md) · [行為準則](CODE_OF_CONDUCT.md) · [項目日記](docs/project-log.md) · [優先級 TODO](docs/todo.md) · [參與貢獻](#參與貢獻)

</div>

---

## 立即試用

助手已經部署上線，在 Telegram 裡打開 **[@GCCpublicgoods_bot](https://t.me/GCCpublicgoods_bot)** 發送 `/start` 即可開始。

郵箱驗證目前暫停。指定 GCC 群組的現任 human 成員可在群內明確 mention bot，亦可直接私訊一般問題；Bot 每次在 Telegram 即時核對群組身份，不會永久升級帳戶。

想改程式或提 Issue，請先看 [貢獻指南](CONTRIBUTING.md)。請從最新 `main` 建立短期功能分支，再向 `main` 開 Pull Request；不要直接推送 `main`。

## 這個專案解決什麼問題

新成員的問題大多重複：GCC 在做什麼、資助怎麼申請、我的專案合不合適。這些問題過去要在群裡反覆回答。

這個助手用已審核資料和官網連結回答問題；資助申請由官網外部表格接收與處理。

## 核心功能

| 功能 | 說明 |
|---|---|
| 分級存取 | 指定 GCC 群組的現任 human 成員可使用群組及私人一般問答；其他用戶和未授權 Agent 只收到歡迎訊息 |
| 連結優先 | 能用官網連結回答的問題不呼叫模型 |
| 多語言 | 依用戶語言使用簡體中文、繁體中文或英文，也可用 `/language` 手動切換 |
| 申請入口 | 前往 GCC 官網確認現行計劃並填寫外部表格；Bot 不收集、評分或提交申請 |
| 群組成員問答 | 在 `GCC_GROUP_ID` 內須明確 mention；現任成員亦可私訊一般問題；一般問答本身不開啟申請或新增管理權限 |
| 用量限制 | 每位用戶每天最多 20 條訊息，群組問答同樣計數 |

## 指令

面向所有用戶：

```text
/privacy                    查看 Bot 目前的資料處理告知
/language                   選擇簡體中文、繁體中文或英文（也可用 `/lang`）
/whoami                     查看目前身份
```

面向管理員：

```text
/grant <user_id 或 @username> regular|gcc_member|ai
/status                     查看統計
/update_values              重新載入價值觀
```

只有 `ADMIN_USER_ID` 指定的 operator 可使用 `/grant`、`/block`、`/unblock`。`/status` 和 `/update_values` 可由該 operator 及 `ADMIN_COMMAND_USER_IDS` 中額外指定的管理員在私訊使用，不受群組成員資格或每日問答限額影響；已封鎖帳號仍不能使用。群組身份不授予管理權限。

## 資料告知

`/privacy` 說明 Bot 目前處理的資料、Fly.io／Telegram／OpenAI 等接收者、已暫停的 SMTP 郵箱驗證及可能殘留的 legacy 資料、尚未設定自動刪除期限的部分，以及 GCC 的公開聯絡渠道。此指令不會在 Bot SQLite 建立用戶或對話記錄，也不計入每日限額；在指定群組內仍須明確 mention bot。詳細技術清冊見[資料流盤點](docs/privacy-data-map.md)，告知邊界與維護規則見[最低限度資料告知](docs/privacy-notice.md)。

## 身份模型

身份由兩個獨立欄位組成，不使用 RBAC：

- `actor_type`：`human` 或 `agent`
- `access_level`：`regular` 或 `gcc_member`

郵箱驗證目前暫停；`/email` 和 `/verify` 不接受新資料。指定群組的現任 human 成員可取得 request-scoped 群組及私人一般問答能力；私人問題會即時透過 Telegram `getChatMember` 核對，不會把帳戶升級為 `gcc_member`，一般問答亦不會開啟申請或新增管理權限。既有專用管理指令的治理另由 `ACCESS-002` 跟進。歷史郵箱 schema 及 dormant implementation 保留作兼容；`PRIV-001F` 按已批准的政策清理 live 舊郵箱資料。舊資料庫中的 `user_kind` 仍會在啟動時自動遷移。

## 快速開始

需要 Python 3.12。

```bash
git clone https://github.com/Swiftevo/gcc-telegram-agent.git
cd gcc-telegram-agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

在 `.env` 中填入設定：

```env
BOT_TOKEN=Telegram Bot Token
ADMIN_USER_ID=唯一身份操作員的 Telegram User ID
ADMIN_COMMAND_USER_IDS=選填，額外管理員的 Telegram User ID，以逗號分隔
GCC_GROUP_ID=GCC Telegram 群組 ID
GROUP_QA_ENABLED=false

OPENAI_API_KEY=OpenAI API Key
AI_MODEL=gpt-4o-mini
AI_MAX_TOKENS=800

DB_PATH=gcc_agent.db

```

> [!WARNING]
> 不要把 `.env`、Token、密碼或金鑰提交到 Git。

啟動：

```bash
python main.py
```

沒有設定 `WEBHOOK_URL` 時使用 Telegram polling。

執行測試：

```bash
python -m tests
```

## 專案結構

專案採用按功能組織的模組化單體：

```text
gcc_agent/
├── access/                  # 身份、授權、Guard 及 dormant 郵箱兼容程式
├── admin/                   # 管理員操作
├── applications/            # 外部申請表引導與歷史草稿兼容
├── common/
│   └── persistence/         # SQLite 遷移和 repositories
├── knowledge/               # GCC 價值觀、專案和案例
├── qa/                      # Prompt、連結優先和 AI 問答
├── telegram/                # Telegram 路由和應用裝配
└── config.py                # 環境變數

migrations/                  # 資料庫初始結構及版本遷移
tests/                       # 按功能組織的測試
main.py                      # 啟動入口
```

根目錄的 `db.py`、`models.py`、`core/` 和 `handlers/` 是舊 import 的相容入口。新程式應放在 `gcc_agent/` 對應模組。

技術棧：Python 3.12、python-telegram-bot、OpenAI API、SQLite、Fly.io。

## 價值觀與申請邊界

`values.yaml` 保存 GCC 使命、資助方向、公開事實邊界和語氣。修改後重新部署，或私訊 Bot 發送 `/update_values` 生效。Bot 內申請收集、評分與管理員申請通知已停用；正式申請只在 GCC 官網外部表格完成。2026-11-23 的 live SQLite 總數核對未發現舊申請草稿、提交或評分；日後如發現舊資料，會跳過自動清理，亦不會轉入外部表格。

## 資料與對話記憶

- 用戶、會話、訊息和申請草稿保存在 SQLite
- GCC 專案和案例保存在 YAML/Markdown
- 每位用戶保留最近 20 條對話
- 30 分鐘無活動後建立新 Session
- 私訊、群組、群組用戶及 Telegram topic 使用相互隔離的 Session
- 價值觀 system prompt 始終位於用戶對話之前

## 公共物品案例資料庫

案例資料保存在 `data/project-case-seeds.yaml`。目前共有 8 筆 schema 0.4.0 案例，覆蓋開源專案、社群資助、單次活動、ETH City 系列、機票支持計劃和 Gitcoin 類別占位共 6 個代表類別。申請額、核准額、實付額、預算、上限、資助線和 milestone 均使用相同的金額、幣別、狀態與來源結構；`case_id` 是 canonical identity，舊 catalog slug 獨立記錄，事實來源統一使用 case-local snapshot ID 清單。

最終遷移驗收會自動核對目前 8 筆 cases、2 條資助線、14 份來源、review 狀態及 AI 使用狀態，並拒絕 `data/` 下散落的第二份案例資料庫。63 筆 legacy 專案中目前有 8 筆映射至 canonical cases，其餘 55 筆仍為 `legacy_only`。Bot 的 deny-by-default runtime gate 目前只放行經內容負責人審核的 OSKey 歷史問答；其申請及核准額以 USD 作公開計價，實際轉帳代幣、撥付期數和金額不公開。其餘案例仍未開放；申請評審亦未獲批准。舊 `projects.yaml` 繼續提供項目索引。新增案例只寫入 canonical database，並須通過來源清理、checksum、review 和 allowed-use 驗證。

## 部署

Production SQLite 的 snapshot、備份、還原演練及事故程序見
[`docs/sqlite-backup-restore.md`](docs/sqlite-backup-restore.md)。

以 Fly.io 為例：

```bash
flyctl auth login
flyctl launch --no-deploy --name 你的應用名稱
flyctl volumes create gcc_agent_data --region nrt --size 1
flyctl secrets set \
  BOT_TOKEN="..." \
  ADMIN_USER_ID="..." \
  GCC_GROUP_ID="..." \
  GROUP_QA_ENABLED="true" \
  OPENAI_API_KEY="..." \
  WEBHOOK_URL="https://你的應用名稱.fly.dev/webhook" \
  WEBHOOK_LISTEN="0.0.0.0" \
  WEBHOOK_SECRET_TOKEN="至少32字元的隨機秘密"
flyctl deploy
```

> [!IMPORTANT]
> 在 Fly.io 上，Webhook 必須監聽 `0.0.0.0` 和 `fly.toml` 的 `internal_port`，否則 Fly 無法把 Telegram webhook 請求轉發給應用。`WEBHOOK_SECRET_TOKEN` 必須是 32–256 個字母、數字、底線或連字號。應用啟動時會自動向 Telegram 註冊 webhook 和 secret；不要再用不帶 secret 的 `setWebhook` URL 手動註冊。本地調試如需只監聽 localhost，可設定 `WEBHOOK_LISTEN=127.0.0.1`。

`GROUP_QA_ENABLED=false` 可即時關閉免郵箱群組問答，不會刪除或改變現有用戶身份及會話資料。

## 參與貢獻

歡迎提交 Issue 和 Pull Request。完整流程和約定見 [CONTRIBUTING.md](CONTRIBUTING.md)，參與時請遵守 [行為準則](CODE_OF_CONDUCT.md)。

簡要流程：

1. 從最新 `main` 拉出 `feat/`、`fix/`、`docs/` 或 `chore/` 分支
2. 改動保持聚焦，並補上對應測試
3. 提交前執行 `python -m tests`
4. 向 **`main`** 開 Pull Request；通過 required checks 後才可合併，不要直接推送 `main`

Issue 標題帶上 `新功能`、`缺陷`、`文檔` 等類型詞，GitHub Actions 會按內容和改動路徑自動打標籤。提交說明請寫 `Refs #編號` 或 `Fixes #編號` 以關聯 Issue。

## 關於 GCC

GCC（Global Chinese Community of Universal Digital Commons）支持以未來方式重塑公共物品的人與專案，立足華語，共連全球。

- 官網：[gccofficial.org](https://www.gccofficial.org)
- 資助申請：[gccofficial.org/application](https://www.gccofficial.org/application)

## 授權

本專案採用 [MIT License](LICENSE)。

## AFFiNE 內部會議問答（可選）

[組長會議問答](docs/affine-meeting-qa.md) 預設關閉。啟用後，只在指定內部群組明確 @ Bot 時讀取允許清單內的會議記錄，回覆附日期與來源；私聊不提供這些內部資料。詳見設定與資料流說明。
