from sqlalchemy import select

from app.core.database import engine, Base, SessionLocal
from app.models.models import User, UserRole, Location, Slot, SlotType
from app.core.security import get_password_hash

def init_models():
    Base.metadata.create_all(bind=engine)

def seed_data():
    db = SessionLocal()
    try:
        # Admin user
        result = db.execute(select(User).where(User.email == "admin@example.com"))
        if not result.scalars().first():
            admin = User(email="admin@example.com", full_name="Admin", role=UserRole.admin, hashed_password=get_password_hash("admin123"))
            db.add(admin)
        # Sample location and slots
        result2 = db.execute(select(Location))
        if not result2.scalars().first():
            loc = Location(name="Central Parking", address="123 Main St")
            db.add(loc)
            db.flush()
            slots = [
                Slot(location_id=loc.id, code=f"A{i}", level="L1", section="East", slot_type=SlotType.regular)
                for i in range(1, 11)
            ]
            for s in slots:
                db.add(s)
        db.commit()
    finally:
        db.close()

def main():
    init_models()
    seed_data()

if __name__ == "__main__":
    main()
