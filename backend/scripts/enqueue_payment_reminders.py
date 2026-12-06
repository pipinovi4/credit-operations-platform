# backend/scripts/enqueue_payment_reminders.py

import asyncio
import json

from app.jobs.payment_reminders import enqueue_payment_reminders
from db.session import AsyncSessionLocal


async def main() -> None:
    async with AsyncSessionLocal() as session:
        result = await enqueue_payment_reminders(session)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())