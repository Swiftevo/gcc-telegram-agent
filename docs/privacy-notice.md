# GCC Telegram Agent minimum data notice

Status: `PRIV-001B` implementation specification  
Last reviewed: 2026-11-24
Evidence baseline: [`privacy-data-map.md`](privacy-data-map.md)

## Purpose and boundary

The Telegram `/privacy` response is a short, current-state operational notice. It
helps a person understand what happens before deciding what to send to the Bot. It
is not a complete privacy policy or legal opinion, and it does not invent a lawful
basis, controller identity, retention period, deletion deadline, or data-subject
request procedure that GCC has not yet approved.

The notice must remain consistent with the verified data inventory. Policy and
implementation decisions remain separated as follows:

- conversation and session retention: `PRIV-001C`;
- identity and email lifecycle: `PRIV-001D`;
- legacy application and scoring records: `PRIV-001E` closed after a zero-count
  live SQLite check; backup and administrator Telegram copies were reviewed under
  `PRIV-001H` to the documented MVP scope;
- automated cleanup: `PRIV-001F`;
- access, export, and deletion requests: `PRIV-001G`;
- provider, backup, log, and production-access governance: `PRIV-001H` MVP
  inventory completed on 2026-12-09; legacy Fly token disposition continues as
  `FLY-TOKEN-001`.

`PRIV-001F` adds a mode-aware retention paragraph only when
`RETENTION_CLEANUP_MODE=apply`: live Q&A sessions are routinely cleared after
30 days since last activity, and eligible unblocked regular identities after
90 inactive days. In `off` or `dry-run`, the notice retains its current-state
wording and does not claim those deletions are active. Backups, logs, and
third-party copies remain outside this live SQLite cleanup.
Production enabled `apply` on 2026-11-24 (Hong Kong time); the first scheduled
cleanup succeeded. Runtime mode remains the source of truth for the notice.

## Published surfaces

| Surface | Behaviour |
|---|---|
| Private chat `/privacy` | Available without email verification, membership, or Q&A access; does not create a user, session, or message row and does not consume the daily limit |
| Configured GCC group | Responds only after an explicit mention, such as `@GCCpublicgoods_bot /privacy`; does not run the group access guard or persist the request |
| `/start` welcome | Links to `/privacy` in Traditional Chinese, Simplified Chinese, and English |
| Repository README | Lists the public command and links to this specification and the detailed data map |

The response language follows the Telegram account locale: `zh-TW` includes Hong
Kong and Macau, `zh-CN` includes Simplified Chinese locales, and English locales
receive English. Other locales fall back to Traditional Chinese, matching the Bot's
existing language behaviour.

## Required disclosure

All three versions disclose the same current facts:

1. Telegram identity, group/topic identifiers, public profile/language, access
   state, questions, and answers can be processed. Old in-Bot application drafts
   can remain in SQLite and backups; new applications use external forms. Email
   verification is paused and accepts no new address or code, while SQLite and
   backups may retain legacy fields or records.
2. For a general private question or `/whoami`, the Bot asks Telegram for the
   person's current membership status in the configured GCC group and updates the SQLite access
   state. This request-scoped access does not promote the account to `gcc_member`.
3. Telegram transports interactions. Fly.io hosts the application, operational
   logs, SQLite volume, and scheduled snapshots; an operator can also create a
   manual SQLite backup in a separately chosen location.
4. OpenAI receives the current question and up to 20 recent messages from the same
   session only when deterministic official-link or established-fact handling does
   not answer it.
5. The Bot does not currently send verification mail through SMTP or new
   application notifications. Old application notifications may remain in a
   GCC administrator's Telegram.
6. Some records do not currently expire automatically. Copies held by providers or
   in an administrator's Telegram are outside a live SQLite deletion.
7. Users should not send passwords, private keys, or unnecessary sensitive data.
   Retention and data-request procedures remain under design and are not promised
   by this notice.
8. The public channel for privacy questions and corrections is
   <https://www.gccofficial.org/contact>.

## Ownership and change control

The GCC bot operator owns technical accuracy and publication of this notice; the
current operations runbooks identify `Swiftevo` as that operator. This operational
role is not a claim that the operator is GCC's legal data controller or a formally
appointed privacy contact. Any formal legal roles require a separate GCC decision;
the `PRIV-001H` MVP access register does not assign them.

The notice must be reviewed whenever a change affects collected fields, persistence,
model context, providers, application notifications, the contact URL, or any
retention/deletion behaviour. A user-visible claim must not be changed without a
matching code/data-flow check and tests in all three languages.

## Verification and rollback

Before release:

```bash
python -m tests
```

After deployment, verify `/privacy` in one private chat and one explicit-mention
request in the configured group, using no sensitive content. Confirm the reply
locale and ensure the group request did not consume the user's daily count or create
a conversation row.

Rollback is the normal application-image rollback. Reverting the change removes the
command and welcome link but does not alter or delete existing database records.

## Shelved email-verification boundary

As of 2026-09-14, new email verification is not a supported product surface:

- `/start`, the three READMEs, and `.env.example` do not invite email or SMTP setup;
- legacy `/email` and `/verify` commands return a localized unavailable response
  without reading arguments, creating a user, saving a challenge, or calling SMTP;
- `/whoami` no longer displays email or verification status;
- the schema, persistence primitives, and implementation remain dormant so no
  historical data is deleted before `PRIV-001D`, `PRIV-001F`, and `PRIV-001G`;
- reactivation requires a new reviewed code change and the policy, provider,
  rate-limit, and end-to-end conditions recorded under `ACCESS-001`.
