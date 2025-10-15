from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import get_db
from app.models.models import AccessEvent, AccessEventType, Slot, SlotStatus
from app.schemas.schemas import AccessEventCreate, AccessEventOut
from app.routers.auth import get_current_active_user, get_current_admin

router = APIRouter()

@router.post("/event", response_model=AccessEventOut)
async def log_event(payload: AccessEventCreate, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    event = AccessEvent(
        slot_id=payload.slot_id,
        vehicle_plate=payload.vehicle_plate,
        event_type=payload.event_type,
        timestamp=datetime.utcnow(),
    )
    # Update slot occupancy for simple demo
    result = db.execute(select(Slot).where(Slot.id == payload.slot_id))
    slot = result.scalars().first()
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    if payload.event_type == AccessEventType.entry:
        slot.status = SlotStatus.occupied
    else:
        slot.status = SlotStatus.available
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

@router.get("/events", response_model=list[AccessEventOut])
async def list_events(db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    result = db.execute(select(AccessEvent).order_by(AccessEvent.timestamp.desc()))
    return result.scalars().all()
