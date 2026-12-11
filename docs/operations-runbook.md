# GCC Telegram Bot Operations Runbook

This runbook covers process, database, Telegram webhook, operations alerts, deploy,
and Machine incidents for `gcc-public-goods-bot`. It must not contain secret
values, user messages, email addresses, application content, or database rows.

## Production data access owner

`PRODUCTION_ACCESS_OPERATOR` is the changeable role for the person authorised to
access production data. GCC has assigned it to the current GCC owner for now.
Keep the named holder and actual platform accounts in a private register based on
[`production-access-register.template.md`](production-access-register.template.md),
not in this public repository. Changing this role assignment does not change Fly,
GitHub, backup or Telegram permissions: review and update each platform separately.
The verified access and backup baseline is recorded in a GCC-controlled local
private register excluded from Git. Review the 15 legacy personal tokens under
`FLY-TOKEN-001`; the MVP inventory does not prove they are unused.
The operator owns routine direct data inspection, backup and restore. GCC also
authorises the current GitHub write collaborators as co-deployment maintainers;
they can indirectly affect production through the main deployment workflow.
Keep their changeable membership in the private register. Do not describe this
arrangement as exclusive effective access by one person.

## `PRIV-001H` minimum access and copy review

- The intended direct production-data access holder is `PRODUCTION_ACCESS_OPERATOR`.
  Verify actual Fly app/org roles, GitHub co-deployment roles, backup locations
  and administrator Telegram chat membership against the private access
  register. Do not commit account names or credentials.
- Review redacted Fly logs after a deploy or operations alert, using event type,
  timestamp and exception class. Do not copy raw user messages, full database
  rows or provider credentials into GitHub issues or the public project log.
  `/opsz` and the existing alert workflow provide the routine signal; no new
  long-term log export is introduced.
- Fly scheduled snapshots are the current recovery copy. On 2026-12-09, a
  read-only Fly CLI check showed `Scheduled snapshots: true` and volume snapshot
  retention of 14 days. All 14 listed snapshots had `created` status and
  per-snapshot retention of 14 days. The dashboard still said 5 days; use CLI
  metadata for the current setting and recheck before a restore. `created`
  metadata is not a per-snapshot restore test; the earlier isolated restore
  drill is recorded under `DATA-001`.
  GCC owner decided on 2026-12-08 not to create new offsite backups for this MVP.
  The production `/data` root had no manual backup directory on 2026-12-09.
  Existing offsite or restore copies have not yet been inventoried. Any temporary
  SQLite copy created for maintenance is tracked privately and cleared after
  verification under [`sqlite-backup-restore.md`](sqlite-backup-restore.md).
- Telegram carries updates and replies; OpenAI receives the current question and
  up to 20 recent messages only on the AI path. SMTP verification is disabled.
  The administrator chat is a one-to-one conversation between the GCC owner
  and Bot. On 2026-12-09 the owner searched it for old application notices and
  found none; this does not prove there were never historical or other-chat
  copies. Bot SQLite cleanup does not delete Telegram, OpenAI or Fly provider
  copies.
- When this role changes, first record the new holder and effective date in the
  private register. Remove the former holder's direct Fly, backup and Telegram
  data access; separately decide whether their GitHub co-deployment role remains
  authorised. Rotate credentials they could use, verify the new holder can
  perform the necessary checks, and verify revoked paths no longer work. Record
  only the completion date and aggregate result in the public project log.

On 2026-12-08 the repository had one GitHub admin and three write collaborators.
The active main ruleset required a PR and one status check, but zero approving
reviews; `FLY_API_TOKEN` was a repository Actions secret used on main deploys.
Therefore GitHub write access offers an indirect production deploy path. GCC
owner accepted the three current write collaborators as co-deployment
maintainers on 2026-12-08. This is an intentional shared deployment boundary,
not a claim that they hold Fly Team membership or perform routine data reads.
The repository approval/deploy boundary is also tracked by `REPO-GOV-001` and
`RELEASE-001`.

## Repository review and emergency release

`main` is the only production branch. A pull request, `Verify release` and
thread resolution are currently required; the 2026-12-10 read-only ruleset
check found zero required approvals and code-owner review disabled. The
`.github/CODEOWNERS` file lists deploy, access, persistence and reviewed-evidence
paths. It requests reviews but **does not enforce an approval**. On 2026-12-10,
the GCC owner chose to keep zero required approvals for this community Bot MVP.
Do not describe CODEOWNERS requests as mandatory reviews. Any later change to
the main ruleset needs a new owner decision and a check that a non-author
reviewer is available.

For an urgent fix, use a short branch and PR with the same required release
check. Request review for CODEOWNERS paths when feasible. If a reviewer is
unavailable, the current zero-approval policy still allows merge after the
required checks; tell the GCC owner and record why. The production operator
may use the incident and rollback procedures below to contain an active
incident. Do not bypass the ruleset, force-push, or disable checks as a routine
hotfix. Document the action without copying secrets or user content into
public records.

The GCC owner assigns a backup operator in the private access register before
granting platform permissions. Training covers reading this runbook, a
non-production deployment/recovery exercise, checking `Verify release`,
identifying the deployed commit/image, and checking `/readyz` and `/opsz`.
The owner placed the first assignment and isolated exercise under
`RELEASE-DRILL-001`; no backup holder is implied by this document.
Record the trainer, date, exercise and effective permissions privately. The
backup is not presumed to hold direct production-data access merely because
they can review or deploy. On replacement, update CODEOWNERS and the register,
remove platform access where appropriate, and verify the old access no longer
works.

Fly's production organization Team page showed one Admin member and no other
members. On 2026-12-09, the app Tokens page showed one app-scoped deploy token
used by the verified GitHub deployment. The legacy personal access token page
listed 15 entries: six marked `flyctl`, eight marked `UI (fly.io)`, and one
marked `Grafana (fly-metrics.net)`. It did not show their purposes or last use.
Do not revoke an unidentified token or claim that the Fly Team page alone
proves exclusive effective access.

### Replace the GitHub deployment token

The existing `main` workflow reads the repository Actions secret `FLY_API_TOKEN`
only for `flyctl deploy --remote-only`, after `Verify release` passes. Fly
[recommends an app-scoped deploy token](https://docs.fly.io/security/tokens/#app-scoped-tokens)
for this CI/CD use. The current secret's value cannot be read back, so token
creation dates cannot identify its Fly token.

1. The GCC production operator creates a named deploy token under the Fly app
   `gcc-public-goods-bot` → Tokens, with an explicit expiry, and records its
   owner and renewal date in the private register. Do not put the token value
   in a chat, issue, PR, terminal log or this repository.
2. The operator replaces the GitHub repository Actions secret `FLY_API_TOKEN`
   with the complete new token value. This does not require a Bot code change.
   Keep existing Fly tokens valid until the replacement has passed a deploy.
3. On the next authorised `main` push or a rerun of its latest successful
   workflow, check that `Verify release` and `Deploy app` both succeed, then
   check `/readyz` and a normal Bot reply. If deployment fails, keep the
   running Machine and investigate the new token's scope before any revocation;
   the old GitHub secret cannot be recovered from GitHub.
4. After a successful deployment, identify legacy tokens by their actual
   purpose and holder before revoking only those confirmed unnecessary. Record
   the result privately. The number or creation date of old tokens alone is
   not a revocation criterion.

On 2026-12-09, the app-scoped token existed with a one-year expiry, the
repository secret had been updated, and a same-commit workflow rerun completed
`Verify release` and `Deploy app` successfully. `/readyz` returned HTTP 200,
and GCC owner confirmed a normal private Bot reply. Existing personal tokens
were not revoked. See the project log for the run and machine evidence.

## Release tool pins (`RELEASE-001`)

All external GitHub Actions in `.github/workflows/` use full commit SHAs, with
the reviewed tag or date in a comment. The Fly setup Action is pinned to the
reviewed commit that was previously reached through `master`, and both the PR
verification job and the production deploy job request `flyctl 0.5.14`.
The PR job checks that this CLI installs and reports the expected version; it
does not use the production token or deploy. Both jobs check that the checked-out
commit equals `GITHUB_SHA`. Only a successful `main` push runs `Deploy app`.

To update a pin, verify the upstream release or commit and its full SHA, review
its change notes and runtime requirements, and submit a PR through the normal
`Verify release` gate. Update the Fly CLI version in both jobs together. Do not
switch a production Action back to a moving branch or major-version tag. If the
new setup fails before deploy, revert its pin in a new tested PR. If a deploy
succeeds but the Bot fails, follow the image rollback procedure below.

After a successful `main` deployment, compare that run's `GITHUB_SHA` with the
`GH_SHA` label for the current Machine, and record the image digest or tag and
Machine ID without user data:

```powershell
flyctl image show -a gcc-public-goods-bot --json
```

Fly image labels are release metadata, not a claim that every base image or pip
dependency is pinned. If the label is absent or mismatched, keep `RELEASE-001`
open and investigate before claiming release traceability.

## Q&A delivery fallback acceptance

Short Q&A replies keep their existing formatting. If Telegram explicitly rejects
entities, the Bot retries that reply once as plain text. Long replies use plain
text chunks of at most 4,000 UTF-16 units, preferring line/word boundaries and
keeping source URLs that fit in one chunk intact. Unbroken tokens longer than
the limit still require a hard split. The full answer and footer are preserved;
application markup appears only on the last chunk. Timeouts and other
errors are not retried, because delivery may already have occurred. A partial
multi-message delivery is possible; the exchange is saved only after all parts
succeed. No message content is added to fallback logs.

After deployment, test ordinary fixed and AI answers in private chat and with an
explicit mention in the configured group. Check a long answer arrives in order
with its sources and footer. Malformed Markdown fallback is tested with mocked
Telegram errors; model output cannot reliably force this condition in production.
Rollback: restore the previous verified image using the release procedure below.
This change has no schema, secret or retention-policy migration.

## Application retirement release check

After the APP-001 / REVIEW-001 merge, verify in a private chat and in the configured
group that a funding application question gives only the current official external
form landing page. Test a Public Fund and a Special Fund question separately, and
check the website's current opening status before describing any round as open.
An old Telegram `intent_apply` or `intent_exit` button must return the external
handoff without asking for a project name or claiming submission. If a test account
has a legacy draft, confirm its next Q&A starts a clean session and does not quote
its draft. `/status` must not show a new-application count. Do not paste draft
contents into logs or a PR.

Rollback uses the previously verified image under the release procedure below;
this restores the old application flow, so disable public use and investigate
before any rollback. The release itself did not delete SQLite draft rows. A
2026-11-23 read-only production aggregate found no legacy application modes,
draft content, submission markers, or score markers. Recheck aggregate counts
before retention cleanup; if legacy data appears, skip those rows and investigate.
Backup and administrator Telegram copies are covered by `PRIV-001H`.

## Live SQLite retention cleanup (`PRIV-001F`)

The Bot defaults to `RETENTION_CLEANUP_MODE=off`. A production deploy alone does
not delete data. `dry-run` logs aggregate candidates without changing rows;
`apply` runs the same checks and then deletes eligible rows in one SQLite
transaction, starting 60 seconds after Bot startup and repeating every 24 hours.
Each run logs only counts and the mode, never IDs, addresses, or message text.
Failures raise `retention_cleanup_failed`; unexpected legacy drafts or invalid
timestamps raise `retention_cleanup_skipped_rows`; special-identity email data or
active agent credentials raise `retention_cleanup_manual_review`. These alerts
contain no user content.

Before enabling deletion after the merge:

1. Confirm the new image is deployed and `/readyz` and `/opsz` are healthy. Run
   `python -m gcc_agent.ops.retention` in the Fly Machine for a read-only preview;
   record aggregate counts only. Expected baseline on 2026-11-23: 42 sessions,
   33 older than 30 days, 6 users, no eligible inactive regular users, and no
   email or credential rows. Candidate counts may change with ongoing use.
2. Follow [`sqlite-backup-restore.md`](sqlite-backup-restore.md) to create and
   confirm an on-demand volume snapshot immediately before the first `apply`.
   If the preview shows legacy application rows, invalid timestamps, special
   email data, or active credentials, review the exception before proceeding.
3. Set `RETENTION_CLEANUP_MODE=apply` for the production app and let the Machine
   restart. Check the first aggregate `retention cleanup mode=apply` log line,
   `/readyz`, `/opsz`, and a normal private/group Q&A. Re-run the read-only
   preview to confirm eligible counts fell as expected. Do not paste user rows
   or message content into an issue or PR.

The cleanup removes both `sessions.messages_json` and related `messages` rows
after 30 days since session last activity. It removes unblocked human/regular
users after 90 days without activity only when they have no remaining sessions
or active credentials; the configured operator and blocked/managed identities
are protected. It removes dormant email challenges, clears email fields on
regular users, and removes already revoked credential hashes. Email fields on
managed identities and active credentials await operator review. Any unexpected
legacy application session is skipped, including its user; no application
content is printed or automatically deleted.

To stop future cleanup, set `RETENTION_CLEANUP_MODE=off`. If an incorrect
deletion occurred, stop cleanup first, preserve the current volume, and follow
the documented snapshot restore procedure; restoring a snapshot also rolls
back legitimate writes since that snapshot, so assess them before restoring.
Backups, logs, administrator Telegram copies, and third-party data remain under
`PRIV-001H` and are not deleted by this job.

## Ownership and alert paths

- The repository owner/on-call maintainer owns GitHub Actions and Fly incidents.
- `ADMIN_USER_ID` receives generic Telegram alerts without user content.
- `Production Readiness Monitor` probes production every 15 minutes. It opens one
  GitHub issue while `/opsz` is failing and closes it after recovery.
- A failed main test/deploy opens a separate GitHub issue linked to the failed run.
- Operators must enable GitHub notifications for this repository; an issue is the
  durable incident record, not proof that a particular person has acknowledged it.

## Identity and access operator

`ADMIN_USER_ID` also retains `/status` and `/update_values`. Optional
`ADMIN_COMMAND_USER_IDS` adds numeric Telegram user IDs for those two private
commands only; it does not grant `/grant`, `/block`, `/unblock`, or alert delivery.
Use comma-separated positive IDs, with no usernames. An unset list adds nobody;
an invalid list fails startup rather than partially granting access. Update the
Fly secret and redeploy to add or remove an ID, then verify the new admin can
use `/status`, a removed admin is denied, and an ordinary user is denied.
These commands remain unavailable to blocked accounts. They do not require
membership in `GCC_GROUP_ID` or consume the 20-per-day Q&A allowance. This
release adds no extra administrator IDs. If authorization is wrong after a
release, remove `ADMIN_COMMAND_USER_IDS` and redeploy; the original operator
in `ADMIN_USER_ID` remains available. Follow the code rollback procedure below
if the command route itself fails.

- The Telegram user ID in `ADMIN_USER_ID` is the sole designated operator for
  `/grant`, `/block`, and `/unblock`. Membership of `GCC_GROUP_ID`, including group
  administrator status, does not confer operator authority. If `ADMIN_USER_ID`
  is unset, these commands deny all callers. A backup operator requires a
  separately approved configuration change; do not share a Telegram account.
- These commands are accepted only in a private chat with the Bot. Targets must
  already have a Bot user row. Use `/whoami` with the target's cooperation to
  identify their numeric Telegram ID; avoid relying on a mutable username.
- `/grant <user_id> ai` marks an existing user as an agent with regular access;
  `/grant <user_id> regular` returns the identity to human/regular. A regular
  human who remains a member of the configured GCC group can still use Q&A.
  Use `/block <user_id>` to revoke Bot Q&A immediately in both private and
  group contexts; `/unblock <user_id>` restores eligibility subject to the
  normal group membership and rate-limit checks.
- Successful, unchanged, invalid, and not-found operator requests are recorded
  in SQLite `operator_actions` with actor, target where known, action, result,
  before/after state, and UTC timestamp. The change and audit insert share a
  transaction: an audit write failure rolls back the access change. Denied
  non-operator attempts go to redacted application logs without command text.
  Do not paste user IDs or audit rows into public GitHub issues.
- After a production merge, verify an ordinary group member cannot `/grant` or
  `/block`; verify the designated operator can block a consenting test account,
  that its group mention and private Q&A are refused, then unblock and verify
  normal eligibility returns. Check the audit results locally through approved
  production access. If any step fails, stop group expansion and follow the
  code rollback procedure below. Database migration 6 adds a table and index;
  code rollback leaves them in place and does not undo recorded changes.

Wallet and receiving-address questions use a fixed reply directing users to
GCC's official contact channel. No current wallet/network has been approved as
Bot answer data. A historical multisig address must never be treated as a
current payment instruction. Input routing covers wallet, deposit, and transfer
phrasing; if the language model nevertheless emits a full Ethereum address,
the Bot replaces that draft before sending or storing it. Test Chinese and
English variants in private and group chats after merge; the general AI must
not provide a destination.

## Endpoint contract

| Endpoint | Purpose | Success | Must not expose |
|---|---|---|---|
| `/healthz` | Process/event-loop liveness | HTTP 200 | config, IDs, paths, counters |
| `/readyz` | Routing readiness | Application and webhook running; startup Telegram call succeeded; cached SQLite schema/read/write-lock probe passed | secrets, DB path, rows, user data |
| `/opsz` | External incident monitor | `/readyz` passes; Telegram API monitor is healthy; no high webhook backlog or recent operational incident | exception text, Telegram error text, user content |
| `/webhook` | Telegram updates | Proxies only to the loopback PTB handler, which still enforces the webhook secret | health data |

Fly uses `/readyz` as a service-level check every 15 seconds. Database readiness
is probed in the background and cached, so public requests cannot repeatedly lock
or scan SQLite. Telegram is intentionally checked by `/opsz`, not Fly readiness:
a Telegram outage should alert operators without making Fly remove the only
Machine from routing.

## Alert matrix

| Failure | Signal and alert | First response |
|---|---|---|
| Machine/process/DB not ready | Fly `/readyz` check fails; external `/opsz` workflow opens an issue | Check Machine state, checks, events, logs, volume mount |
| Main test or deploy fails | `Fly Deploy` run fails and opens a run-specific issue | Inspect the first failed step; do not retry blindly |
| Telegram API unreachable three times | `/opsz` becomes 503; external monitor opens an issue | Check Telegram status, DNS/network, token validity and logs |
| Webhook URL mismatch, new Telegram delivery error, or backlog ≥20 | Generic Telegram admin alert; `/opsz` remains degraded for at least 30 minutes; GitHub issue follows | Inspect `getWebhookInfo`, public endpoint, secret and recent deploy |
| Unhandled update exception | Redacted traceback in Fly logs, generic admin alert, `/opsz` degradation | Identify exception type and affected feature; never paste user content into an issue |

Alerts are deduplicated per event for 15 minutes. If Telegram itself is down, its
fallback message can also fail; the independent GitHub `/opsz` monitor is the
secondary path.

## Initial triage

Run these read-only commands first from PowerShell:

```powershell
flyctl status -a gcc-public-goods-bot
flyctl checks list -a gcc-public-goods-bot
flyctl logs -a gcc-public-goods-bot --no-tail
flyctl releases -a gcc-public-goods-bot --image
flyctl image show -a gcc-public-goods-bot --json
```

Then check:

1. Exactly one expected `nrt` Machine is `started` and the `/data` volume remains mounted.
2. `/healthz`, `/readyz`, and `/opsz` return HTTP 200. A 503 JSON body contains only booleans.
3. The image `GH_SHA` matches the intended main merge commit.
4. Logs show database initialization, bot startup, `getMe`, and `setWebhook`, with tokens redacted.
5. The latest main Actions run completed both `Verify release` and `Deploy app`.

Do not restart before collecting status, check, event, release, and redacted log
evidence. A restart can erase the timing needed to diagnose an intermittent issue.

## Webhook incident

1. Confirm `/readyz` and `/opsz` separately. If readiness passes but operations
   fails, the process and DB are available and the incident is probably external
   Telegram/webhook state.
2. Check startup and delivery logs for redacted `getMe`/`setWebhook` results.
3. Confirm the registered URL is `https://gcc-public-goods-bot.fly.dev/webhook`,
   pending updates are below 20, and no new last-error timestamp exists. Never
   print `BOT_TOKEN` or `WEBHOOK_SECRET_TOKEN`.
4. If URL or secret registration is wrong, correct the Fly secret/config and
   redeploy through a tested PR. Do not manually register a webhook without the secret.
5. After recovery, require `/opsz` 200 and pending updates to fall; inspect one
   allowed, non-personal-data Telegram question only if group disruption is acceptable.

## Database readiness incident

`/readyz` verifies access to `schema_migrations` and a SQLite write transaction
that is rolled back without changing data. If it fails:

1. Confirm `/data` is mounted and the configured DB file exists inside the intended Machine.
2. Check for lock contention, read-only filesystem errors, full volume, or failed migration.
3. Do not delete, replace, or copy the live SQLite file while the bot is writing.
4. Follow [`sqlite-backup-restore.md`](sqlite-backup-restore.md) for integrity,
   snapshot, backup, or restore work.

## Code rollback

Before a local or CI image build, keep `.git`, `internal/`, `.env` and local
backup/database files outside the Docker context via `.dockerignore`.
`IMAGE-CONTEXT-001` has an isolated Docker build check with harmless sentinels.
If this rule is removed or the image contains one of those paths, stop the
release and rebuild from a corrected context. Reverting the ignore rule is not
a safe rollback because it can reintroduce private material into an image.

Fly rollback means redeploying a known-good earlier image; it does not reverse
SQLite migrations or restore data.

1. Identify the last verified image:

   ```powershell
   flyctl releases -a gcc-public-goods-bot --image
   ```

2. Compare its timestamp and image with the project log and successful Actions run.
3. Redeploy that exact image using the normal rolling strategy:

   ```powershell
   flyctl deploy -a gcc-public-goods-bot --image registry.fly.io/gcc-public-goods-bot:KNOWN_GOOD_TAG
   ```

4. Verify Machine state, Fly checks, all three endpoints, redacted startup logs,
   webhook pending/error state, and a safe application-level smoke test.
5. Record the incident, selected image, reason, operator, timestamps, checks and
   follow-up fix in `docs/project-log.md`. Never record secret values.

If the faulty release changed data or schema, stop and use the SQLite restore
runbook. Redeploying an old image against an incompatible newer schema can worsen
the incident.

## Isolated image rollback drill

The `Isolated image rollback drill` GitHub workflow builds two immutable
repository revisions on an ephemeral runner. Its known-good revision is the
verified PR #104 merge, after the Docker context protection. It starts the
current image, switches to the known-good image, then switches back to current.
All three stages reuse one disposable SQLite database and check the image digest,
schema version, SQLite quick check, `/healthz`, `/readyz`, `/opsz`, startup log and
elapsed time. The health app is the image's actual operations module, with Bot
and Telegram initialization simulated by a local probe. The workflow has
read-only repository permission and receives no Fly or Telegram token, production
volume, webhook or real user traffic.
Changes to the workflow or probe receive an automatic PR preflight. That
preflight does not replace the backup operator's manual run after merge.

1. GCC owner names a backup operator in the Git-ignored access register. The
   operator need only have GitHub repository access to run the workflow; this
   does not grant Fly or production-data access.
2. After the workflow is present on `main`, the backup operator selects **Actions
   → Isolated image rollback drill → Run workflow**, using `main`. Record the
   workflow run URL, actor, current and known-good commit/image SHA, start and
   finish times in the private register. The public project log records only the
   run URL, result, schema version, endpoint status and total elapsed time.
3. Confirm the three stages are in order and every endpoint is 200. Compare
   their schema version and SQLite integrity result; a rollback to an image that
   cannot read the shared schema fails the drill. Check the single-line probe
   startup logs and stage timings. If any build, database or endpoint check fails,
   stop, retain the failed run as evidence and investigate before a new attempt.

This proves the isolated image switch and basic database/ops compatibility for
these two revisions. It does not prove a real Telegram reply, Fly release
rollback, production data restore or future schema compatibility. A production
drill still requires a separate maintenance window and authorization. Do not
use an image from before the Docker context fix as the known-good image.

## Quarterly exercise

Once per quarter, the owner should use `workflow_dispatch` on the readiness
monitor, verify Fly checks, trace a simulated alert without exposing user data,
and rehearse image selection up to—but not including—the production redeploy.
Any actual rollback drill must use an approved maintenance window and record its
result in the project log.
