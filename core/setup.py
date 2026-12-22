from datetime import datetime, timedelta
from sqlalchemy import text
from core.database import Base, engine, SessionLocal
from core.models import Doctor, Slot


DOCTORS = [
    {"id": "ahmed", "name": "Dr. Ahmed", "specialty": "General Medicine"},
    {"id": "sara", "name": "Dr. Sara", "specialty": "Pediatrics"},
    {"id": "mohamed", "name": "Dr. Mohamed", "specialty": "Dermatology"},
    {"id": "ali", "name": "Dr. Ali", "specialty": "Cardiology"},
]


def setup_database() -> None:
    Base.metadata.create_all(bind=engine)

    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()

    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE chunks ADD COLUMN IF NOT EXISTS embedding vector(384)"))
        conn.commit()

    with SessionLocal() as db:
        if db.query(Doctor).count() == 0:
            for doc in DOCTORS:
                db.add(Doctor(**doc))
        if db.query(Slot).count() == 0:
            base = datetime(2026, 12, 23, 17, 0)
            for doc in DOCTORS:
                for i in range(5):
                    start = base + timedelta(hours=i)
                    db.add(
                        Slot(
                            id=f"{doc['id']}-{i}",
                            doctor_id=doc["id"],
                            start=start,
                            booked=False,
                        )
                    )
        db.commit()


if __name__ == "__main__":
    setup_database()
    print("Database setup complete.")
    