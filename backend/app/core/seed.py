"""Idempotent seed script creating ONE demo parent account labelled 'DEMO ACCOUNT'."""
from datetime import datetime, timezone
import logging

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import Child, Parent, ParentalSettings

logger = logging.getLogger("sentinelkid.seed")

DEMO_EMAIL = "demo@sentinelkid.org"
DEMO_PASSWORD = "DemoUser!2026"


def seed_demo_account() -> dict:
    db = SessionLocal()
    try:
        legacy = db.query(Parent).filter(Parent.email == "demo@sentinelkid.local").first()
        if legacy:
            db.delete(legacy)
            db.flush()
        parent = db.query(Parent).filter(Parent.email == DEMO_EMAIL).first()
        created = False
        if not parent:
            parent = Parent(
                email=DEMO_EMAIL,
                full_name="DEMO ACCOUNT (Parent)",
                password_hash=hash_password(DEMO_PASSWORD),
                role="parent",
                consent_accepted=True,
                consent_timestamp=datetime.now(timezone.utc),
                is_demo_account=True,
            )
            db.add(parent)
            db.flush()
            created = True

        existing_children = db.query(Child).filter(Child.parent_id == parent.id).all()
        if not existing_children:
            child_one = Child(
                parent_id=parent.id,
                name="Aarav (Demo Child)",
                age_group="7_10",
                avatar_color="amber",
                monitoring_enabled=True,
                disclosure_acknowledged=True,
            )
            child_two = Child(
                parent_id=parent.id,
                name="Diya (Demo Teen)",
                age_group="11_13",
                avatar_color="violet",
                monitoring_enabled=True,
                disclosure_acknowledged=True,
            )
            db.add_all([child_one, child_two])
            db.flush()

            db.add_all([
                ParentalSettings(
                    child_id=child_one.id,
                    monitoring_enabled=True,
                    age_group="7_10",
                    sensitivity="high",
                    daily_screen_time_limit_minutes=90,
                ),
                ParentalSettings(
                    child_id=child_two.id,
                    monitoring_enabled=True,
                    age_group="11_13",
                    sensitivity="medium",
                    daily_screen_time_limit_minutes=120,
                ),
            ])

        db.commit()
        logger.info("Seed check complete for DEMO ACCOUNT (%s), created=%s", DEMO_EMAIL, created)
        return {"email": DEMO_EMAIL, "created": created}
    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    result = seed_demo_account()
    print(f"DEMO ACCOUNT ready: {result['email']} (newly_created={result['created']})")
