from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import Booking, Invoice, Slot
from app.routers.auth import get_current_admin

router = APIRouter()

@router.get("/summary")
async def summary(db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    now = datetime.utcnow()
    start_day = datetime(now.year, now.month, now.day)

    todays_bookings = (db.execute(select(func.count()).select_from(Booking).where(Booking.start_time >= start_day))).scalar()
    revenue_today = (db.execute(select(func.coalesce(func.sum(Invoice.amount), 0.0)).where(Invoice.status == 'paid'))).scalar()
    total_slots = (db.execute(select(func.count()).select_from(Slot))).scalar()

    return {
        "todays_bookings": todays_bookings or 0,
        "revenue_paid_total": float(revenue_today or 0.0),
        "total_slots": total_slots or 0,
    }
