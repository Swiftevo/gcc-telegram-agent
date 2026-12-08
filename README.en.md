<div align="center">

<img src="docs/assets/banner.jpg" alt="GCC Telegram AI Assistant" width="100%">

# GCC Telegram AI Assistant

A Telegram AI assistant for public goods: it answers questions and directs applicants to GCC's official forms.

[![Telegram](https://img.shields.io/badge/Telegram-@GCCpublicgoods__bot-2CA5E0?logo=telegram&logoColor=white)](https://t.me/GCCpublicgoods_bot)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Website](https://img.shields.io/badge/Website-gccofficial.org-1a1a1a)](https://www.gccofficial.org)
[![Contributing](https://img.shields.io/badge/Contributing-guide-orange.svg)](CONTRIBUTING.md)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · **English**

[Contributing](CONTRIBUTING.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Project log](docs/project-log.md) · [Prioritized TODO](docs/todo.md) · [How to contribute](#contributing)

</div>

---

## Try it now

The assistant is already deployed. Open **[@GCCpublicgoods_bot](https://t.me/GCCpublicgoods_bot)** in Telegram and send `/start`.

Email verification is paused. Current human members of the configured GCC group may explicitly mention the Bot there or ask a general question in private. The Bot checks current Telegram group membership for each private request and does not permanently promote the account.

To change code or open an Issue, start with the [contributing guide](CONTRIBUTING.md). Create a short-lived branch from the latest `main`, then open a Pull Request against `main`; never push directly to `main`.

## What this project solves

Newcomers ask the same questions: what GCC does, how to apply for funding, and whether a project is a fit. Those threads used to land in the group over and over.

This assistant answers from reviewed material and official links. Applications are submitted and processed through external forms on the GCC website.

## Features

| Feature | Description |
|---|---|
| Tiered access | Current human members of the configured GCC group may use group and private general Q&A; other users and unauthorized agents get a welcome message only |
| Link-first answers | Questions that match official pages skip the model |
| Languages | Simplified Chinese, Traditional Chinese, or English from the user locale, with manual switching via `/language` |
| Application entry | Check current programmes and use the official external forms; the Bot does not collect, score, or submit applications |
| Group-member Q&A | Explicit mention is required in `GCC_GROUP_ID`; current members may also ask general questions privately; general Q&A itself enables no application or new admin capability |
| Rate limit | 20 messages per user per day, including group Q&A |

## Commands

For everyone:

```text
/privacy                    Show the Bot's current data-processing notice
/language                   Choose Simplified Chinese, Traditional Chinese, or English (`/lang` also works)
/whoami                     Show current identity
```

For administrators:

```text
/grant <user_id or @username> regular|gcc_member|ai
/status                     Show statistics
/update_values              Reload values
```

Only the operator named by `ADMIN_USER_ID` may use `/grant`, `/block`, and `/unblock`. The operator and additional administrators listed in `ADMIN_COMMAND_USER_IDS` may use `/status` and `/update_values` in a private chat without group membership or the daily Q&A quota; blocked accounts remain denied. Group membership never grants management authority.

## Data notice

`/privacy` explains the data the Bot currently processes, recipients including Fly.io, Telegram, and OpenAI, the paused SMTP email-verification path and possible legacy data, the parts that do not yet expire automatically, and GCC's public contact channel. The command creates no user or conversation record in the Bot's SQLite database and does not consume the daily limit; an explicit bot mention is still required in the configured group. See the [data-flow inventory](docs/privacy-data-map.md) for technical detail and the [minimum data notice](docs/privacy-notice.md) for scope and maintenance rules.

## Identity model

Identity uses two independent fields instead of RBAC:

- `actor_type`: `human` or `agent`
- `access_level`: `regular` or `gcc_member`

Email verification is paused; `/email` and `/verify` accept no new data. Current human members of the configured group receive request-scoped group and private general-Q&A capability. Private questions use Telegram `getChatMember` for a live check; the account is not promoted to `gcc_member`, and general Q&A enables no application or new admin capability. Governance of existing dedicated management commands remains under `ACCESS-002`. Legacy email schema and dormant implementation remain for compatibility; `PRIV-001F` handles old live email data under the approved retention policy. Legacy `user_kind` rows still migrate at startup.

## Quick start

Python 3.12 is required.

```bash
git clone https://github.com/Swiftevo/gcc-telegram-agent.git
cd gcc-telegram-agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`:

```env
BOT_TOKEN=Telegram Bot Token
ADMIN_USER_ID=Telegram User ID of the sole identity operator
ADMIN_COMMAND_USER_IDS=Optional comma-separated Telegram User IDs for additional administrators
GCC_GROUP_ID=GCC Telegram group ID
GROUP_QA_ENABLED=false

OPENAI_API_KEY=OpenAI API Key
AI_MODEL=gpt-4o-mini
AI_MAX_TOKENS=800

DB_PATH=gcc_agent.db
```

> [!WARNING]
> Never commit `.env`, tokens, passwords, or secret keys.

Run:

```bash
python main.py
```

Telegram polling is used when `WEBHOOK_URL` is unset.

Tests:

```bash
python -m tests
```

## Project structure

The codebase is a feature-oriented modular monolith:

```text
gcc_agent/
├── access/                  # Identity, authorization, guard, dormant email compatibility
├── admin/                   # Administrator operations
├── applications/            # External-form handoff and legacy draft compatibility
├── common/
│   └── persistence/         # SQLite migrations and repositories
├── knowledge/               # GCC values, projects, and cases
├── qa/                      # Prompts, link-first answers, and AI Q&A
├── telegram/                # Telegram routing and app composition
└── config.py                # Environment settings

migrations/                  # Initial schema and versioned migrations
tests/                       # Feature-oriented tests
main.py                      # Entry point
```

Root-level `db.py`, `models.py`, `core/`, and `handlers/` are compatibility facades. Add new code under `gcc_agent/`.

Stack: Python 3.12, python-telegram-bot, OpenAI API, SQLite, Fly.io.

## Values and application boundary

`values.yaml` stores GCC's mission, funding priorities, public-fact boundaries, and tone. Redeploy after edits, or send `/update_values` in a private chat with the Bot. In-Bot collection, scoring, and administrator application notifications are disabled. Formal applications are submitted only through external forms on the GCC website. A 2026-11-23 live SQLite aggregate found no legacy application drafts, submissions, or scores; any unexpected legacy row is excluded from automatic cleanup and is not transferred to external forms.

## Data and conversation memory

- Users, sessions, messages, and application drafts live in SQLite
- GCC projects and cases live in YAML/Markdown
- The latest 20 messages are kept per user
- A new session starts after 30 minutes of inactivity
- Private chats, groups, group users, and Telegram topics use isolated sessions
- The values system prompt always precedes user conversation context

## Public-goods case database

Cases live in `data/project-case-seeds.yaml`. The database currently contains eight schema 0.4.0 cases across six representative categories: open-source projects, community funding, one-off events, the ETH City series, travel scholarships, and a Gitcoin placeholder. Requested, approved, disbursed, budget, cap, funding-track, and milestone values use the same amount, currency, status, and source structure. `case_id` is the canonical identity, the legacy catalog slug is recorded separately, and factual sources use case-local snapshot-ID lists.

The final migration audit automatically checks the current eight cases, two funding tracks, 14 sources, review states and AI-use state, and rejects a second case database under `data/`. Eight of the 63 legacy projects map to canonical cases; the other 55 remain `legacy_only`. The Bot's deny-by-default runtime gate now admits only OSKey for content-owner-reviewed historical Q&A. Its requested and approved amounts use USD as the public reporting unit; the actual transfer token, payment stages and amounts are not disclosed. Other cases remain closed, and application review is not approved. The frozen `projects.yaml` catalog continues to supply the project index. New cases go only to the canonical database and must pass source-cleaning, checksum, review, and allowed-use validation.

## Deploy

Example on Fly.io:

```bash
flyctl auth login
flyctl launch --no-deploy --name your-app
flyctl volumes create gcc_agent_data --region nrt --size 1
flyctl secrets set \
  BOT_TOKEN="..." \
  ADMIN_USER_ID="..." \
  GCC_GROUP_ID="..." \
  GROUP_QA_ENABLED="true" \
  OPENAI_API_KEY="..." \
  WEBHOOK_URL="https://your-app.fly.dev/webhook" \
  WEBHOOK_LISTEN="0.0.0.0" \
  WEBHOOK_SECRET_TOKEN="random-secret-with-at-least-32-characters"
flyctl deploy
```

> [!IMPORTANT]
> On Fly.io, the webhook must listen on `0.0.0.0` and the `internal_port` from `fly.toml`; otherwise Fly cannot forward Telegram webhook requests to the app. `WEBHOOK_SECRET_TOKEN` must contain 32–256 letters, numbers, underscores, or hyphens. The app registers the webhook and secret with Telegram during startup; do not manually call `setWebhook` without the secret. For local debugging, set `WEBHOOK_LISTEN=127.0.0.1` if you only want localhost.

Set `GROUP_QA_ENABLED=false` to immediately disable email-free group Q&A without deleting or changing existing user identities or session data.

## Contributing

Issues and Pull Requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the full process and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community standards.

Short path:

1. Branch `feat/`, `fix/`, `docs/`, or `chore/` from the latest `main`
2. Keep the change focused and add tests
3. Run `python -m tests` before you push
4. Open the Pull Request against **`main`**; merge only after required checks pass, and never push directly to `main`

Put type words such as `enhancement`, `bug`, or `docs` in the Issue title so Actions can label it. Reference issues with `Refs #n` or `Fixes #n` in the commit message.

## About GCC

GCC (Global Chinese Community of Universal Digital Commons) supports people and projects reshaping public goods for the future, rooted in Chinese-speaking communities and connected globally.

- Website: [gccofficial.org](https://www.gccofficial.org)
- Grant application: [gccofficial.org/application](https://www.gccofficial.org/application)

## License

This project is licensed under the [MIT License](LICENSE).

## Optional internal AFFiNE meeting Q&A

[Team-lead meeting Q&A](docs/affine-meeting-qa.md) is disabled by default. When enabled, explicit Bot mentions in the designated internal group can query allowlisted meeting records with dates and source links. These internal documents are not available in private messages. See the configuration and data-flow guide before activation.
