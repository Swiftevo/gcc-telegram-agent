# 如何贡献

感谢你愿意改进 GCC Telegram AI 助手。这份文档说明怎么参与，以及提交时要遵守的约定。

编码 Agent 与多人维护的开工顺序、运行结构和资料边界统一见
[`docs/ai-agent-guide.md`](docs/ai-agent-guide.md)。

提问或报告问题请开 [Issue](https://github.com/Swiftevo/gcc-telegram-agent/issues)。准备改代码请发 Pull Request。更完整的行为约定见 [行为准则](CODE_OF_CONDUCT.md)。

## 分支约定

| 分支 | 用途 |
|---|---|
| `main` | 生产。已部署的 [@GCCpublicgoods_bot](https://t.me/GCCpublicgoods_bot) 以这条为准 |
| `feat/...`、`fix/...`、`docs/...`、`chore/...` | 从最新 `main` 建立的短生命周期工作分支 |

项目采用 trunk-based 流程，不使用长期 `dev` 集成分支。不要直接向 `main` 推送；默认流程：

```text
origin/main  →  feat/简短说明  →  PR 合入 origin/main  →  自动部署 production
```

一次 PR 只包含一个可独立审查、测试和回退的改动。多人可以在各自的短期分支并行工作，
但不要在没有 PR 的情况下把分支内容推入 `main`。

## 开发环境

需要 Python 3.12。

```bash
git clone https://github.com/Swiftevo/gcc-telegram-agent.git
cd gcc-telegram-agent
git switch main
git pull --ff-only
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m tests
```

不要把 `.env`、Token、密码或密钥提交到 Git。本地服务只能绑定 `127.0.0.1`，不要把本机端口暴露到公网。

## 提交 Issue

开 Issue 前先搜索是否已有同类讨论。

标题尽量带上类型词，方便自动打标签，例如：

- `新功能：……` 或 `enhancement: …`
- `缺陷：……` 或 `bug: …`
- `文档：……`
- 涉及身份、邮箱验证时加上「身份」或 `access`
- 涉及 GitHub Actions 时加上「工作流」或 `GitHub Actions`

正文请写清：

1. 要解决的问题或目标
2. 复现步骤或期望行为
3. 实际行为（若是缺陷）
4. 环境信息（Python 版本、polling / webhook、是否本地运行）

## 提交代码

1. 从最新 `main` 拉出工作分支，名称用英文短横线，例如 `feat/grant-status`、`fix/email-otp`、`docs/update-runbook`。
2. 一次 PR 只做一件事。重构和功能改动分开。
3. 新逻辑放在 `gcc_agent/` 对应模块。根目录的 `db.py`、`models.py`、`core/`、`handlers/` 只是兼容入口，不要在那里加新功能。
4. 行为变化要有测试，放在 `tests/` 下对应目录（`access`、`applications`、`knowledge`、`persistence`、`qa`）。
5. 提交前在本地跑：

   ```bash
   python -m tests
   ```

6. 向 **`main`** 开 Pull Request；不要直接推送 `main`。

### 提交说明

用简短的祈使句，说明「为什么」而不是罗列改了哪些文件。推荐前缀：

| 前缀 | 用途 |
|---|---|
| `feat:` | 新功能 |
| `fix:` | 缺陷修复 |
| `docs:` | 文档 |
| `test:` | 测试 |
| `refactor:` | 不改变对外行为的结构调整 |
| `chore:` | 构建、依赖、仓库杂项 |

关联 Issue 时在说明里写 `Refs #编号`。该 PR 合入后应关闭 Issue 时写 `Fixes #编号`。

### Pull Request

PR 标题与提交说明同样清晰。请按仓库的 PR 模板填写范围、资料边界、验证、部署影响与回退；至少说明：

- **Summary**：改了什么、为什么
- **Test plan**：你怎么验证的（命令、Telegram 操作路径）

GitHub Actions 会按改动路径给 PR 打标签。请确认 CI 通过后再请求审查。

required checks 及适用的审查要求通过后，由维护者合入 `main`。合并会触发 production
部署，因此不要把未完成、未经验证或混合多个目的的改动合入 `main`。

## 代码约定

- 面向用户的文案同时考虑简体中文、繁体中文和英文。
- 外部输入不要拼进 SQL 或 shell；排序字段必须白名单。
- 日志不要打印密码、Token、验证码或邮箱等敏感信息。
- 非公开接口默认拒绝未授权访问；资源访问要做归属校验。
- 不要新增无鉴权的 debug / internal 接口。
- 本地或文档中的监听地址使用 `127.0.0.1`，不要写成 `0.0.0.0`。

不确定是否安全时，按「有风险」处理，并在 PR 里写明。

## 项目案例与证据数据

新的资助案例只写入 `data/project-case-seeds.yaml`，不要向 legacy
`projects.yaml` 增加记录。先阅读 `docs/project-data-pipeline.md`，并使用
`data/templates/` 下的案例及 sanitized application 模板。

不要在 `data/` 留下旧 schema、archive 或第二份 case database YAML；版本历史由 Git
保存。新增、删除或修改案例／资助线／来源时，必须在同一个 PR 更新
`data/project-case-migration.yaml` 的 `canonical_inventory`，validator 会用实际资料重算核对。

来源文件必须经过清理、登记处理状态并计算 checksum；不要复制逐票身份、wallet／ENS、
逐票日期或 voting power、访问密码、私人申请或内部评审。未知的拨款、milestone 或成果保持
`unknown`／`pending_reconciliation`，不得由提案或网页标签推断。

所有结构化金额使用 `amount`、`currency`、`status`、`source_snapshot_ids` 和 `notes`；
不要新增 `_usd` 字段，也不要为了填字段把 USDC、其他代币或未确认币别换算成 USD。

`case_id` 是 canonical identity；`legacy_project_slug` 只用于映射冻结的 `projects.yaml`。
事实来源一律使用 case-local `source_snapshot_ids`；`reference_urls` 只是参考入口，未保存为
registered snapshot 前不可作为证据。不要重新加入 `canonical_project_id`、`source_urls` 或
claim-level `source_snapshot_id`。

这个公开 repo 的本地 evidence 只允许 `public`，或已经人工清理并批准的 `redacted`。
`internal`／`private` 申请及投票资料只保留 status、access level 和不含 URL 的一般说明；
`document_ref`、`snapshot_id`、`summary` 必须留空，实际文件须存放在 repo 之外。

不要把 schema-valid 或已汇入等同于可供 Bot 回答。启用一个 canonical case 前必须按
`docs/project-case-runtime.md` 完成 case／source review、明确加入 `bot_qa`、解除所有
`pending_reconciliation`，检查实际 runtime projection，并更新 migration inventory。

修改案例或来源后同时运行：

```bash
python -m gcc_agent.knowledge.validate_cases
python -m tests
```

## 文档

用户能直接感知的变化，请同步 `README.md`。若改了安装、命令或贡献流程，也请更新 `README.zh-TW.md`、`README.en.md` 和本文件。

有疑问可以直接开 Issue，或在 PR 里 @ 维护者。
