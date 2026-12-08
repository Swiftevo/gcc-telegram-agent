<div align="center">

<img src="docs/assets/banner.jpg" alt="GCC Telegram AI 助手" width="100%">

# GCC Telegram AI 助手

可选的 [AFFiNE 内部组长会议问答](docs/affine-meeting-qa.md) 默认关闭；启用后仅在指定内部群组明确 mention Bot，读取已授权会议文件并附上日期和来源。私聊不提供这些内部资料。

面向公共物品的 Telegram AI 助手：回答问题，并引导申请者使用 GCC 官网表格。

[![Telegram](https://img.shields.io/badge/Telegram-@GCCpublicgoods__bot-2CA5E0?logo=telegram&logoColor=white)](https://t.me/GCCpublicgoods_bot)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Website](https://img.shields.io/badge/Website-gccofficial.org-1a1a1a)](https://www.gccofficial.org)
[![Contributing](https://img.shields.io/badge/Contributing-guide-orange.svg)](CONTRIBUTING.md)

**简体中文** · [繁體中文](README.zh-TW.md) · [English](README.en.md)

[贡献指南](CONTRIBUTING.md) · [行为准则](CODE_OF_CONDUCT.md) · [项目日志](docs/project-log.md) · [优先级 TODO](docs/todo.md) · [参与贡献](#参与贡献)

</div>

---

## 立即试用

助手已经部署上线，在 Telegram 里打开 **[@GCCpublicgoods_bot](https://t.me/GCCpublicgoods_bot)** 发送 `/start` 即可开始。

邮箱验证目前暂停。指定 GCC 群组的当前 human 成员可在群内明确提及 bot，也可直接私聊一般问题；Bot 每次通过 Telegram 即时核对群组身份，不会永久升级帐户。

想改代码或提 Issue，请先看 [贡献指南](CONTRIBUTING.md)。请从最新 `main` 建立短期功能分支，再向 `main` 开 Pull Request；不要直接推送 `main`。

## 这个项目解决什么问题

新成员的问题大多重复：GCC 在做什么、资助怎么申请、我的项目合不合适。这些问题过去要在群里反复回答。

这个助手用已审核资料和官网链接回答问题；资助申请由官网外部表格接收与处理。

## 核心功能

| 功能 | 说明 |
|---|---|
| 分级访问 | 指定 GCC 群组的当前 human 成员可使用群组及私聊一般问答；其他用户和未授权 Agent 只收到欢迎信息 |
| 链接优先 | 能用官网链接回答的问题不调用模型 |
| 多语言 | 按用户语言使用简体中文、繁体中文或英文，也可用 `/language` 手动切换 |
| 申请入口 | 前往 GCC 官网确认当前计划并填写外部表格；Bot 不收集、评分或提交申请 |
| 群组成员问答 | 在 `GCC_GROUP_ID` 内须明确 mention；当前成员也可私聊一般问题；一般问答本身不启用申请或新增管理权限 |
| 用量限制 | 每位用户每天最多 20 条消息，群组问答同样计数 |

## 命令

面向所有用户：

```text
/privacy                    查看 Bot 当前的数据处理说明
/language                  选择简体中文、繁体中文或英文（也可用 `/lang`）
/whoami                     查看当前身份
```

面向管理员：

```text
/grant <user_id 或 @username> regular|gcc_member|ai
/status                     查看统计
/update_values              重新载入价值观
```

仅 `ADMIN_USER_ID` 指定的 operator 可使用 `/grant`、`/block`、`/unblock`。`/status` 和 `/update_values` 可由该 operator 及 `ADMIN_COMMAND_USER_IDS` 中额外指定的管理员在私聊使用，不受群组成员资格或每日问答限额影响；已封锁账号仍不能使用。群组身份不授予管理权限。

## 数据告知

`/privacy` 说明 Bot 当前处理的数据、Fly.io／Telegram／OpenAI 等接收方、已暂停的 SMTP 邮箱验证及可能残留的 legacy 数据、尚未设定自动删除期限的部分，以及 GCC 的公开联系渠道。该指令不会在 Bot SQLite 建立用户或对话记录，也不计入每日限额；在指定群组内仍须明确 mention bot。详细技术清单见[数据流盘点](docs/privacy-data-map.md)，告知范围与维护规则见[最低限度数据告知](docs/privacy-notice.md)。

## 身份模型

身份由两个独立字段组成，不使用 RBAC：

- `actor_type`：`human` 或 `agent`
- `access_level`：`regular` 或 `gcc_member`

邮箱验证目前暂停；`/email` 和 `/verify` 不接受新数据。指定群组的当前 human 成员可获得 request-scoped 群组及私聊一般问答能力；私聊问题会即时通过 Telegram `getChatMember` 核对，不会把帐户升级为 `gcc_member`，一般问答也不会启用申请或新增管理权限。现有专用管理命令的治理另由 `ACCESS-002` 跟进。历史邮箱 schema 及 dormant implementation 保留作兼容；`PRIV-001F` 按已批准的政策清理 live 旧邮箱数据。旧数据库中的 `user_kind` 仍会在启动时自动迁移。

## 快速开始

需要 Python 3.12。

```bash
git clone https://github.com/Swiftevo/gcc-telegram-agent.git
cd gcc-telegram-agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

在 `.env` 中填入配置：

```env
BOT_TOKEN=Telegram Bot Token
ADMIN_USER_ID=唯一身份操作员的 Telegram User ID
ADMIN_COMMAND_USER_IDS=可选，额外管理员的 Telegram User ID，以逗号分隔
GCC_GROUP_ID=GCC Telegram 群组 ID
GROUP_QA_ENABLED=false

OPENAI_API_KEY=OpenAI API Key
AI_MODEL=gpt-4o-mini
AI_MAX_TOKENS=800

DB_PATH=gcc_agent.db

```

> [!WARNING]
> 不要把 `.env`、Token、密码或密钥提交到 Git。

启动：

```bash
python main.py
```

没有配置 `WEBHOOK_URL` 时使用 Telegram polling。

运行测试：

```bash
python -m tests
```

## 项目结构

项目采用按功能组织的模块化单体：

```text
gcc_agent/
├── access/                  # 身份、授权、Guard 及 dormant 邮箱兼容代码
├── admin/                   # 管理员操作
├── applications/            # 外部申请表引导与历史草稿兼容
├── common/
│   └── persistence/         # SQLite 迁移和 repositories
├── knowledge/               # GCC 价值观、项目和案例
├── qa/                      # Prompt、链接优先和 AI 问答
├── telegram/                # Telegram 路由和应用装配
└── config.py                # 环境变量

migrations/                  # 数据库初始结构及版本迁移
tests/                       # 按功能组织的测试
main.py                      # 启动入口
```

根目录的 `db.py`、`models.py`、`core/` 和 `handlers/` 是旧 import 的兼容入口。新代码应放在 `gcc_agent/` 对应模块。

技术栈：Python 3.12、python-telegram-bot、OpenAI API、SQLite、Fly.io。

## 价值观与申请边界

`values.yaml` 保存 GCC 使命、资助方向、公开事实边界和语气。修改后重新部署，或私聊 Bot 发送 `/update_values` 生效。Bot 内申请收集、评分与管理员申请通知已停用；正式申请只在 GCC 官网外部表格完成。2026-11-23 的 live SQLite 汇总未发现旧申请草稿、提交或评分；今后如发现旧资料，会跳过自动清理，也不会转入外部表格。

## 数据与对话记忆

- 用户、会话、消息和申请草稿保存在 SQLite
- GCC 项目和案例保存在 YAML/Markdown
- 每位用户保留最近 20 条对话
- 30 分钟无活动后建立新 Session
- 私聊、群组、群组用户及 Telegram topic 使用相互隔离的 Session
- 价值观 system prompt 始终位于用户对话之前

## 公共物品案例资料库

案例资料保存在 `data/project-case-seeds.yaml`。目前共有 8 笔案例，覆盖 6 个代表类别：开源项目、社区资助、单次活动、ETH City 系列、机票支持计划和 Gitcoin 类别占位。

schema 0.4.0 分成两层，并以相同的金额、币别、状态与来源结构记录申请额、核准额、实付额、预算、上限、资助线和 milestone。`case_id` 是 canonical identity，旧 catalog slug 独立记录；事实来源统一使用 case-local snapshot ID 列表：

- `schema/project-case-database.schema.json`：定义整个资料库文件，包括 `schema_version`、`updated_at`、`purpose` 和 `cases`
- `schema/project.schema.json`：定义单个案例，包括公开记录、资金结构、公共物品维度、影响证据、原始资料指针、投票记录和 AI 初审引用方式

这批资料是可追溯的 canonical database，不等同于完整 GCC 历史资助库。最终迁移验收会自动核对目前 8 笔 cases、2 条资助线、14 份来源、review 状态及 AI 使用状态，并拒绝 `data/` 下散落的第二份案例资料库。63 笔 legacy 项目中目前有 8 笔映射至 canonical cases，其余 55 笔仍为 `legacy_only`。Bot 的 deny-by-default runtime gate 目前仅放行经内容负责人审核的 OSKey 历史问答；其申请及核准额以 USD 作公开计价，实际转账代币、拨付期数和金额不公开。其余案例仍未开放；申请评审亦未获批准。旧 `projects.yaml` 继续提供项目索引。新增案例只写入 canonical database，并须通过来源清理、checksum、review 和 allowed-use 验证。

## 部署

以 Fly.io 为例：

```bash
flyctl auth login
flyctl launch --no-deploy --name 你的应用名称
flyctl volumes create gcc_agent_data --region nrt --size 1
flyctl secrets set \
  BOT_TOKEN="..." \
  ADMIN_USER_ID="..." \
  GCC_GROUP_ID="..." \
  GROUP_QA_ENABLED="true" \
  OPENAI_API_KEY="..." \
  WEBHOOK_URL="https://你的应用名称.fly.dev/webhook" \
  WEBHOOK_LISTEN="0.0.0.0" \
  WEBHOOK_SECRET_TOKEN="至少32字符的随机秘密"
flyctl deploy
```

> [!IMPORTANT]
> 在 Fly.io 上，公开入口必须监听 `0.0.0.0` 和 `fly.toml` 的 `internal_port`，否则 Fly 无法把请求转发给应用。Production 的入口层再把 `/webhook` 转交到 `127.0.0.1:WEBHOOK_INTERNAL_PORT` 的 PTB handler。`WEBHOOK_SECRET_TOKEN` 必须是 32–256 个字母、数字、下划线或连字符，并由 PTB handler 验证。应用启动时会自动向 Telegram 注册 webhook 和 secret；不要再用不带 secret 的 `setWebhook` URL 手动注册。本地调试如需只监听 localhost，可设置 `WEBHOOK_LISTEN=127.0.0.1`。

Production 的公开入口同时提供不含敏感资料的 `/healthz`、`/readyz` 和
`/opsz`。Fly 使用 `/readyz` 控制 routing／deployment，GitHub Actions 每 15 分钟
检查 `/opsz` 并在异常时建立 incident。操作及 rollback 步骤见
[`docs/operations-runbook.md`](docs/operations-runbook.md)。

`GROUP_QA_ENABLED=false` 可即时关闭免邮箱群组问答，不会删除或改变现有用户身份及会话资料。

## 参与贡献

欢迎提交 Issue 和 Pull Request。完整流程和约定见 [CONTRIBUTING.md](CONTRIBUTING.md)，参与时请遵守 [行为准则](CODE_OF_CONDUCT.md)。

简要流程：

1. 从最新 `main` 拉出 `feat/`、`fix/`、`docs/` 或 `chore/` 分支
2. 改动保持聚焦，并补上对应测试
3. 提交前运行 `python -m tests`
4. 向 **`main`** 开 Pull Request；通过 required checks 后才可合并，不要直接推送 `main`

Issue 标题带上 `新功能`、`缺陷`、`文档` 等类型词，GitHub Actions 会按内容和改动路径自动打标签。提交说明请写 `Refs #编号` 或 `Fixes #编号` 以关联 Issue。

## 关于 GCC

GCC（Global Chinese Community of Universal Digital Commons）支持以未来方式重塑公共物品的人与项目，立足华语，共连全球。

- 官网：[gccofficial.org](https://www.gccofficial.org)
- 资助申请：[gccofficial.org/application](https://www.gccofficial.org/application)

## 许可证

本项目采用 [MIT License](LICENSE)。
