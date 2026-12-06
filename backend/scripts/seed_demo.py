"""
Seed the database with fictional demo data.

Creates one user per role, a set of applications in different stages,
credits with payment schedules, reminders and promotions.

All names, phones, emails and documents are fictional.

Usage (inside the backend container):
    python -m scripts.seed_demo          # seed once; skips if demo data exists
    python -m scripts.seed_demo --reset  # remove previous demo data and seed again
"""

from __future__ import annotations

import argparse
import asyncio
import random
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import delete, select

import app.models  # noqa: F401  (registers all mappers)
from app.models import (
    Admin,
    Application,
    Broker,
    Credit,
    CreditPaymentItem,
    CreditReminder,
    Promotion,
    User,
    Worker,
)
from app.models.entities.credits.credit import CreditStatus
from app.models.entities.credits.credit_reminder import ReminderStatus
from app.models.entities.marketing.promotion import PromotionEnum
from app.models.entities.users.teamlead import DepartmentEnum as TeamLeadDepartment, TeamLead
from app.models.entities.users.worker import DepartmentEnum
from app.services.auth.password import PasswordService
from db.session import AsyncSessionLocal

DEMO_PASSWORD = "Demo12345!"
DEMO_EMAIL_DOMAIN = "example.com"
# Telegram IDs in this range are reserved for demo applications.
DEMO_TELEGRAM_ID_BASE = 900_000_000_000

RNG = random.Random(42)

APPLICANTS = [
    # full_name, country, phone, city
    ("Ada Lovelace", "GB", "+447700900001", "London"),
    ("Alan Turing", "GB", "+447700900002", "Manchester"),
    ("Grace Hopper", "US", "+12025550101", "New York"),
    ("Katherine Johnson", "US", "+12025550102", "Hampton"),
    ("Marie Curie", "FR", "+33155500001", "Paris"),
    ("Emmy Noether", "DE", "+4930555000001", "Berlin"),
    ("Hedy Lamarr", "DE", "+4930555000002", "Munich"),
    ("Srinivasa Ramanujan", "IN", "+919800000001", "Chennai"),
    ("Hypatia Alexandrou", "GR", "+302105550001", "Athens"),
    ("Ibn Sina", "AE", "+971555000001", "Dubai"),
    ("Margaret Hamilton", "CA", "+14165550101", "Toronto"),
    ("Edsger Dijkstra", "CA", "+14165550102", "Vancouver"),
]

EMPLOYMENT = ["employed", "self_employed", "unemployed", "retired"]
MARITAL = ["single", "married", "divorced", "widowed"]
BANKS = ["Northwind Bank", "Contoso Credit", "Fabrikam Finance", "Tailspin Savings"]


def _email(username: str) -> str:
    return f"{username}@{DEMO_EMAIL_DOMAIN}"


def _application_data(full_name: str, country: str, phone: str, city: str) -> dict:
    slug = full_name.lower().replace(" ", ".")
    return {
        "country": country,
        "full_name": full_name,
        "phone": phone,
        "email": f"{slug}@example.com",
        "loan_amount": RNG.choice([5000, 10000, 15000, 25000, 40000]),
        "id_number": f"DEMO{RNG.randint(100000, 999999)}",
        "reg_address": f"{RNG.randint(1, 120)} Example Street, {city}",
        "actual_address": f"{RNG.randint(1, 120)} Sample Avenue, {city}",
        "dob": f"{RNG.randint(1960, 2000)}-{RNG.randint(1, 12):02d}-{RNG.randint(1, 28):02d}",
        "marital_status": RNG.choice(MARITAL),
        "employment_status": RNG.choice(EMPLOYMENT),
        "income_net_monthly": RNG.choice([1800, 2500, 3200, 4500, 6000]),
    }


async def _demo_exists(session) -> bool:
    result = await session.execute(
        select(User.id).where(User.email == _email("admin"))
    )
    return result.scalar_one_or_none() is not None


async def _reset(session) -> None:
    demo_apps = select(Application.id).where(
        Application.telegram_id >= DEMO_TELEGRAM_ID_BASE
    )
    await session.execute(delete(Application).where(Application.id.in_(demo_apps)))
    await session.execute(
        delete(Promotion).where(Promotion.description.like("[demo]%"))
    )
    users = (
        await session.execute(
            select(User).where(User.email.like(f"%@{DEMO_EMAIL_DOMAIN}"))
        )
    ).scalars().all()
    for user in users:
        await session.delete(user)
    await session.flush()


async def seed(reset: bool = False) -> None:
    async with AsyncSessionLocal() as session:
        if reset:
            await _reset(session)
        elif await _demo_exists(session):
            print("Demo data already exists. Use --reset to recreate it.")
            return

        now = datetime.now(UTC)
        pwd = PasswordService.hash(DEMO_PASSWORD)

        def base_user(username: str) -> dict:
            return dict(
                username=username,
                email=_email(username),
                password_hash=pwd,
                is_active=True,
                is_verified=True,
                verified_at=now,
            )

        admin = Admin(**base_user("admin"), is_super_admin=True)
        team_lead = TeamLead(**base_user("teamlead"), department=TeamLeadDepartment.ALPHA)
        workers = [
            Worker(**base_user("worker"), team_lead=team_lead, department=DepartmentEnum.ALPHA),
            Worker(**base_user("worker2"), team_lead=team_lead, department=DepartmentEnum.BETA),
        ]
        brokers = [
            Broker(**base_user("broker"), company_name="Demo Brokerage", region=["EU", "NA"]),
            Broker(**base_user("broker2"), company_name="Sample Partners", region=["AS"]),
        ]
        session.add_all([admin, team_lead, *workers, *brokers])
        await session.flush()

        # Application stages: new -> taken by worker -> taken by broker -> credit
        applications: list[Application] = []
        for i, (name, country, phone, city) in enumerate(APPLICANTS):
            created = now - timedelta(days=RNG.randint(1, 60), hours=RNG.randint(0, 23))
            app = Application(
                telegram_id=DEMO_TELEGRAM_ID_BASE + i,
                data=_application_data(name, country, phone, city),
                created_at=created,
            )
            stage = i % 4
            if stage >= 1:
                app.worker = workers[i % len(workers)]
                app.taken_at_worker = created + timedelta(hours=2)
            if stage >= 2:
                app.broker = brokers[i % len(brokers)]
                app.taken_at_broker = created + timedelta(days=1)
            applications.append(app)
        session.add_all(applications)
        await session.flush()

        statuses = [
            CreditStatus.NEW,
            CreditStatus.TREATMENT,
            CreditStatus.APPROVED,
            CreditStatus.COMPLETED,
            CreditStatus.REJECTED,
        ]
        with_broker = [a for a in applications if a.broker_id is not None]
        for idx, app in enumerate(with_broker):
            status = statuses[idx % len(statuses)]
            credit = Credit(
                application_id=app.id,
                worker_id=app.worker_id,
                broker_id=app.broker_id,
                status=status,
                issued_at=(app.taken_at_broker or now).replace(tzinfo=None),
                comment="Demo credit",
            )
            if status in (CreditStatus.APPROVED, CreditStatus.COMPLETED):
                amount = float(app.data["loan_amount"])
                monthly = round(amount / 12 * 1.08, 2)
                first_payment = date.today() + timedelta(days=RNG.randint(-20, 20))
                credit.approved_amount = amount
                credit.monthly_payment = monthly
                credit.bank_name = RNG.choice(BANKS)
                credit.first_payment_date = datetime.combine(first_payment, datetime.min.time(), UTC)
                credit.broker_amount = round(amount * 0.03, 2)
                credit.total_amount = round(monthly * 12, 2)
                credit.payment_items = [
                    CreditPaymentItem(
                        bank_name=credit.bank_name,
                        bank_approved_amount=amount,
                        bank_monthly_payment=monthly,
                        bank_payment_date=first_payment + timedelta(days=30 * n),
                        order_idx=n,
                    )
                    for n in range(3)
                ]
                credit.reminders = [
                    CreditReminder(
                        created_by=admin.id,
                        remind_at=now + timedelta(days=RNG.randint(1, 14)),
                        status=RNG.choice([ReminderStatus.NEW, ReminderStatus.IN_PROGRESS]),
                        comment="Call the client before the next payment",
                    )
                ]
            session.add(credit)

        session.add_all([
            Promotion(promotion_type=PromotionEnum.GENERAL, description="[demo] Reduced rate for first-time applicants", is_active=True),
            Promotion(promotion_type=PromotionEnum.ALPHA, description="[demo] Bonus for brokers in Q4", is_active=True),
            Promotion(promotion_type=PromotionEnum.BETA, description="[demo] Archived spring campaign", is_active=False),
        ])

        await session.commit()

    print("Demo data created.")
    print(f"Password for every demo account: {DEMO_PASSWORD}")
    for username in ("admin", "teamlead", "worker", "worker2", "broker", "broker2"):
        print(f"  {_email(username)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed fictional demo data.")
    parser.add_argument("--reset", action="store_true", help="remove existing demo data first")
    args = parser.parse_args()
    asyncio.run(seed(reset=args.reset))


if __name__ == "__main__":
    main()
