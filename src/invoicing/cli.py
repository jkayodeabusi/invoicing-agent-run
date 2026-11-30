"""Helper commands.

    python -m invoicing.cli reset              wipe the database and reload the demo data
    python -m invoicing.cli show-hash EMAIL    show the Argon2 settings stored in a user's password hash
"""
import sys

from .db import SessionLocal
from .models import User
from .passwords import _hasher
from .seed import init_db, reset_db


def show_hash(email: str) -> None:
    init_db()
    with SessionLocal() as db:
        user = db.query(User).filter_by(email=email).one_or_none()
    if user is None:
        print(f"No user {email}")
        return
    params = user.password_hash.split("$")[3]          # e.g. m=8192,t=1,p=1
    print(f"{email}")
    print(f"  stored hash settings : {params}")
    print(f"  settings for new hashes: m={_hasher.memory_cost},t={_hasher.time_cost},p={_hasher.parallelism}")
    print("  (m = memory in KiB, t = passes over memory, p = parallel lanes)")


def main(argv: list[str]) -> None:
    if argv[:1] == ["reset"]:
        reset_db()
        print("Database reset. Demo data loaded.")
    elif argv[:1] == ["show-hash"] and len(argv) == 2:
        show_hash(argv[1])
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
