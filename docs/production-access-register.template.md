# Production access register template

Keep the completed register in GCC-controlled private storage. Do not commit personal accounts, access tokens, backup locations or a filled copy to this public repository.

`PRODUCTION_ACCESS_OPERATOR` is the changeable role assignment for the person authorised to access production data. The current GCC owner holds this role for now; replace the holder in the private register when responsibility changes. This key is not a Bot environment variable and does not grant access by itself. Fly, GitHub and other platform permissions must be changed in those platforms and checked separately.

| Field | Private register value |
|---|---|
| `PRODUCTION_ACCESS_OPERATOR` holder | |
| Effective date and GCC approver | |
| Fly production app, logs, volume and snapshots: accounts and roles verified | |
| Fly legacy personal tokens: purpose, holder, last use and required revocation checked | |
| GitHub repository and deployment: accounts and roles verified | |
| GitHub Actions deployment secret scope and protected approval path verified | |
| Manual backup location and authorised access verified | |
| Administrator Telegram chat and other provider access verified | |
| Fly snapshot setting, effective retention and most recent usable snapshot verified | |
| Known exceptions and follow-up owner | |
| Last review, next review and removal record | |

The assignment above is an owner decision, not evidence that other accounts have already been removed. Record actual access only after checking each platform. `PRIV-001H` remains open until the access and backup boundaries are verified.
