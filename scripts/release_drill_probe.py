"""Offline release drill probe using the image's actual DB and ops modules.

Only the disposable GitHub Actions Docker workflow runs this script. Telegram
initialization is simulated; no Bot token, webhook registration or user traffic
is involved.
"""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from gcc_agent.common.persistence.database import connect, init_db
from gcc_agent.ops.runtime import (
    OperationalState,
    build_operations_web_application,
    check_database_readiness,
)


async def main() -> None:
    await init_db()
    database_ready = await check_database_readiness()
    if not database_ready:
        raise RuntimeError("drill database readiness failed")
    async with connect(readonly=True) as db:
        async with db.execute("PRAGMA quick_check") as cursor:
            integrity = (await cursor.fetchone())[0]
        async with db.execute("SELECT MAX(version) FROM schema_migrations") as cursor:
            schema_version = (await cursor.fetchone())[0]
    if integrity != "ok" or not isinstance(schema_version, int):
        raise RuntimeError("drill database schema/integrity check failed")

    simulated_application = SimpleNamespace(
        running=True,
        updater=SimpleNamespace(running=True),
    )
    state = OperationalState(telegram_initialized=True, database_ready=True)
    app = build_operations_web_application(simulated_application, state, 8081)
    app.listen(8080, address="0.0.0.0")
    print(
        f"offline drill probe ready schema_version={schema_version} "
        "sqlite=ok telegram=simulated",
        flush=True,
    )
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
