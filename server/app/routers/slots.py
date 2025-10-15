from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import Slot, SlotStatus
from app.schemas.schemas import SlotCreate, SlotOut
from app.routers.auth import get_current_admin

router = APIRouter()

@router.post("/", response_model=SlotOut)
async def create_slot(payload: SlotCreate, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    slot = Slot(
        location_id=payload.location_id,
        code=payload.code,
        level=payload.level,
        section=payload.section,
        slot_type=payload.slot_type,
        size=payload.size,
        has_qr=payload.has_qr,
    )
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot

@router.get("/", response_model=list[SlotOut])
async def list_slots(db: Session = Depends(get_db)):
    result = db.execute(select(Slot))
    return result.scalars().all()

@router.patch("/{slot_id}/status", response_model=SlotOut)
async def update_slot_status(slot_id: int, status: SlotStatus, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    result = db.execute(select(Slot).where(Slot.id == slot_id))
    slot = result.scalars().first()
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    slot.status = status
    db.commit()
    db.refresh(slot)
    return slot
