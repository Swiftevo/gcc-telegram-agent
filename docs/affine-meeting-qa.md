# Internal AFFiNE meeting Q&A

This optional feature is disabled by default. It reads only explicitly approved
team-lead meeting documents, in one designated internal Telegram group.
It does not enable AFFiNE document writes, private-message document access,
or access to the rest of the workspace.

## Interaction

In the approved group, explicitly mention the Bot and ask, for example:

- `@your_bot 最新組長例會記錄`
- `@your_bot 組長會 20261201 的技術組重點是什麼？`
- `@your_bot 資助組有什麼阻塞？` (follow-up in the same user/topic context)
- `@your_bot 退出會議` (end the meeting context)

An explicit document date selects that approved date. Otherwise the default is
the latest record with filled group-update tables, with a separate note when
a newer approved document has unfilled group updates. Unknown table formats are
reported as unknown, not assumed empty. Blank discussion templates are not
decisions. The result includes document titles, dates and AFFiNE links.

The operator maintains a document-ID allowlist. Newly created meeting documents
are not automatically exposed; add them only after confirming they belong to
the approved meeting series. A request for any other document/date fails closed.

## Configuration and private bridge provisioning

Configure the following on the Bot server, outside the public repository:

```ini
AFFINE_QA_ENABLED=false
AFFINE_ALLOW_ADMIN_SESSION=false
AFFINE_GROUP_ID=<approved negative Telegram chat ID>
AFFINE_WORKSPACE_ID=<approved AFFiNE workspace ID>
AFFINE_MEETING_DOC_IDS=<approved doc ID>,<approved doc ID>
AFFINE_BRIDGE_DIR=/data/private-affine-skill/bridge
AFFINE_CREDENTIALS_FILE=/data/private-affine-session/credentials.json
```

Provision `gcc-foundation/gcc-skills` privately at a reviewed immutable commit.
Its `skills/affine-docs-crud/bridge` directory must be at `AFFINE_BRIDGE_DIR`,
with dependencies installed using `npm ci --ignore-scripts`. The current
adapter targets the AFFiNE 0.27.4 bridge protocol. The public Bot repository
contains no copy of private skill source, private documents, document IDs,
workspace IDs or credentials. Node.js 22 is supplied by the Docker image;
Python 3.12 remains the application runtime.

Use a dedicated non-admin AFFiNE Viewer with access only to the approved
workspace. The adapter verifies current account features and refuses Admin
sessions before joining the workspace by default. An account owner may explicitly
approve an existing Admin session with `AFFINE_ALLOW_ADMIN_SESSION=true`.
That exception gives the backend an Admin credential; the document allowlist
limits the application interface, not the credential's underlying privileges.
Do not enable this exception without the account owner's informed approval.
Sign in privately with the skill's `login --password-stdin`
command, using the configured credential path. Protect the credential directory
with mode 0700 and the file with 0600 on the Linux host. Do not copy a personal
desktop session into production. This adapter does not accept passwords or
perform automatic sign-in; a session expires after approximately 14 days and
requires renewal. Never commit credentials or put them in Telegram messages.

The Bot must be able to verify requesters with `getChatMember` in the internal
group (Telegram generally requires the Bot to be an administrator for reliable
queries about other users). The group is separate from the public/general
`GCC_GROUP_ID`. Its members do not gain administrative privileges.

## Data flow

For each mentioned meeting request, the server verifies exact chat identity,
human sender, live membership, block status and the existing daily quota.
It then reads allowlisted AFFiNE documents via GraphQL/session authentication
and WebSocket/Yjs. The adapter reconstructs table cells in stored order.
Credential-bearing access URLs are omitted before model processing.

The current question, selected meeting excerpts and at most eight recent
meeting messages are sent to the existing OpenAI service for summarisation.
The answer and source links are sent to the approved Telegram group. This
adds internal meeting content to the Bot's model-processing data flow; the
owner must approve the audience and processing before activation.

Meeting conversation context is in memory, separated by group, user and topic,
and cleared after 30 minutes of inactivity or restart. It never enters general
QA context or conversation SQLite tables. Ordinary user identity and quota
records still use the existing persistence path. Group/Telegram copies remain
outside the Bot's deletion control. `/privacy` includes this feature's notice
when enabled. Changing the group/workspace/document allowlist invalidates old
meeting context. Membership is checked again before every follow-up.

## Verification and rollout

```bash
python -m tests
node --test integrations/affine/format.test.mjs
```

Before activation, verify the private bridge, Viewer session, approved group
and document list; review the three-language privacy disclosure. Set
`AFFINE_QA_ENABLED=true` only after these are ready. The application rejects
incomplete enabled configuration at startup. In a controlled group test,
verify a mentioned query and follow-up with source links, a missing date,
and that private messages and other groups cannot obtain source content.
Do not change real group memberships just to test failure cases; these are
covered by automated tests.

Disable with `AFFINE_QA_ENABLED=false` and restart/redeploy. No document or
database migration is required, and no AFFiNE content is modified.

The Docker image and actual Telegram delivery must be verified on deployment;
local unit tests do not constitute a live group test.
