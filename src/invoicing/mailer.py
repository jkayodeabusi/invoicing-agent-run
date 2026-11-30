"""Development mailer: prints each email to the server console and keeps it in OUTBOX for tests."""
OUTBOX: list[dict] = []


def send(to: str, subject: str, body: str) -> None:
    OUTBOX.append({"to": to, "subject": subject, "body": body})
    print(f"\n[dev mail] to={to}\n[dev mail] subject={subject}\n[dev mail] {body}\n", flush=True)
