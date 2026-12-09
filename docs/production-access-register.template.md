# Production access register template

Keep the completed register in GCC-controlled private storage. Do not commit personal accounts, access tokens, backup locations or a filled copy to this public repository.

`PRODUCTION_ACCESS_OPERATOR` is the changeable role assignment for routine direct production data operations. The current GCC owner holds this role for now; replace the holder in the private register when responsibility changes. The current GitHub write collaborators are authorised co-deployment maintainers and have an indirect route to production through the deploy workflow. Keep their roster here, not in the public repository. This key is not a Bot environment variable and does not grant access by itself. Fly, GitHub and other platform permissions must be changed in those platforms and checked separately.

| Field | Private register value |
|---|---|
| `PRODUCTION_ACCESS_OPERATOR` holder | |
| GitHub co-deployment maintainers and effective dates | |
| Effective date and GCC approver | |
| Fly production app, logs, volume and snapshots: accounts and roles verified | |
| Fly legacy personal tokens: purpose, holder, last use and required revocation checked | |
| GitHub repository and deployment: accounts and roles verified | |
| GitHub Actions deployment secret scope and protected approval path verified | |
| Fly app deploy token owner, scope, expiry and renewal date | |
| Manual backup location and authorised access verified | |
| Administrator Telegram chat and other provider access verified | |
| Fly snapshot setting, effective retention and most recent usable snapshot verified | |
| Known exceptions and follow-up owner | |
| Last review, next review and removal record | |

The assignment above is an owner decision, not evidence that other accounts have already been removed. Record actual access only after checking each platform. The 2026-12-09 MVP inventory is kept in a local private copy excluded from Git; individual legacy token disposition remains open under `FLY-TOKEN-001`.
