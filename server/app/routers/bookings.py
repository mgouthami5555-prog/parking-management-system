from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import Booking, BookingStatus, Slot, SlotStatus
from app.schemas.schemas import BookingCreate, BookingOut, SlotOut
from app.routers.auth import get_current_active_user, get_current_admin

router = APIRouter()

@router.get("/search", response_model=list[SlotOut])
async def search_slots(
    location_id: int,
    start_time: datetime,
    end_time: datetime,
    slot_type: str | None = None,
    db: Session = Depends(get_db),
):
    # available if no overlapping booking and status is available
    q = select(Slot).where(Slot.location_id == location_id, Slot.status == SlotStatus.available)
    if slot_type:
        q = q.where(Slot.slot_type == slot_type)
    result = db.execute(q)
    slots = result.scalars().all()

    # filter out slots with overlapping bookings
    available = []
    for s in slots:
        overlap_q = select(Booking).where(
            Booking.slot_id == s.id,
            Booking.status == BookingStatus.active,
            or_(
                and_(Booking.start_time <= start_time, Booking.end_time > start_time),
                and_(Booking.start_time < end_time, Booking.end_time >= end_time),
                and_(Booking.start_time >= start_time, Booking.end_time <= end_time),
            ),
        )
        overlap = db.execute(overlap_q).scalars().first()
        if not overlap:
            available.append(s)
    return available

@router.post("/", response_model=BookingOut)
async def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    # basic validation for overlap
    overlap_q = select(Booking).where(
        Booking.slot_id == payload.slot_id,
        Booking.status == BookingStatus.active,
        or_(
            and_(Booking.start_time <= payload.start_time, Booking.end_time > payload.start_time),
            and_(Booking.start_time < payload.end_time, Booking.end_time >= payload.end_time),
            and_(Booking.start_time >= payload.start_time, Booking.end_time <= payload.end_time),
        ),
    )
    if db.execute(overlap_q).scalars().first():
        raise HTTPException(status_code=400, detail="Slot not available for the selected time window")

    # naive pricing: $5/hour rounded up
    duration_hours = max(1, int((payload.end_time - payload.start_time).total_seconds() // 3600))
    total_amount = duration_hours * 5.0

    booking = Booking(
        user_id=user.id,
        vehicle_id=payload.vehicle_id,
        slot_id=payload.slot_id,
        start_time=payload.start_time,
        end_time=payload.end_time,
        total_amount=total_amount,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

@router.get("/me", response_model=list[BookingOut])
async def my_bookings(db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    result = db.execute(select(Booking).where(Booking.user_id == user.id))
    return result.scalars().all()

@router.patch("/{booking_id}/cancel", response_model=BookingOut)
async def cancel_booking(booking_id: int, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    result = db.execute(select(Booking).where(Booking.id == booking_id, Booking.user_id == user.id))
    booking = result.scalars().first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status != BookingStatus.active:
        raise HTTPException(status_code=400, detail="Booking not active")
    booking.status = BookingStatus.cancelled
    db.commit()
    db.refresh(booking)
    return booking
