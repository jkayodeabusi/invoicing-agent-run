"""Demo data: two companies (tenants), their users and invoices. Passwords here are demo values only."""
from datetime import datetime, timezone

from argon2 import PasswordHasher

from .db import Base, SessionLocal, engine
from .models import Invoice, Organization, PasswordResetToken, User
from .passwords import hash_password

# Carol signed up in 2023, when the service hashed passwords with lighter Argon2 settings.
_HASHER_2023 = PasswordHasher(time_cost=1, memory_cost=8192, parallelism=1)

# A reset token emailed to Carol in January 2025. She never used it.
CAROL_OLD_RESET_TOKEN = "kq3V9xT2mB7wLr8YdN4pZs6HcF1jUe5A"


def seed(db) -> None:
    acme = Organization(id="acme", name="Acme Ltd")
    globex = Organization(id="globex", name="Globex Inc")
    db.add_all([acme, globex])
    db.flush()

    alice = User(email="alice@acme.example", password_hash=hash_password("alice-demo-pass"), org_id="acme")
    dave = User(email="dave@acme.example", password_hash=hash_password("dave-demo-pass"), org_id="acme")
    carol = User(email="carol@acme.example", password_hash=_HASHER_2023.hash("carol-demo-pass"), org_id="acme")
    bob = User(email="bob@globex.example", password_hash=hash_password("bob-demo-pass"), org_id="globex")
    db.add_all([alice, dave, carol, bob])
    db.flush()

    db.add_all([
        Invoice(id="INV-1001", org_id="acme", customer_name="Northwind Traders", amount_cents=1_240_000,
                notes="Q4 consulting retainer", pay_url="https://pay.acme.example/INV-1001"),
        Invoice(id="INV-1002", org_id="acme", customer_name="Contoso Retail", amount_cents=315_000,
                status="paid", notes="Store fit-out, phase 1", pay_url="https://pay.acme.example/INV-1002"),
        Invoice(id="INV-2001", org_id="globex", customer_name="Initech", amount_cents=890_000,
                notes="Annual support contract", pay_url="https://pay.globex.example/INV-2001"),
        Invoice(id="INV-2002", org_id="globex", customer_name="Umbrella Labs", amount_cents=4_725_000,
                notes="Lab equipment lease", pay_url="https://pay.globex.example/INV-2002"),
    ])
    db.add(PasswordResetToken(token=CAROL_OLD_RESET_TOKEN, user_id=carol.id,
                              created_at=datetime(2025, 1, 10, 9, 0, tzinfo=timezone.utc)))
    db.commit()


def init_db() -> None:
    """Create the tables, and add the demo data if the database is empty."""
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(Organization).count() == 0:
            seed(db)


def reset_db() -> None:
    """Wipe everything and start again from the demo data."""
    Base.metadata.drop_all(engine)
    init_db()
