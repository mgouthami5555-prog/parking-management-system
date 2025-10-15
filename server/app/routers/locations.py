from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import Location
from app.schemas.schemas import LocationCreate, LocationOut
from app.routers.auth import get_current_admin

router = APIRouter()

@router.post("/", response_model=LocationOut)
async def create_location(payload: LocationCreate, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    location = Location(name=payload.name, address=payload.address)
    db.add(location)
    db.commit()
    db.refresh(location)
    return location

@router.get("/", response_model=list[LocationOut])
async def list_locations(db: Session = Depends(get_db)):
    result = db.execute(select(Location))
    return result.scalars().all()
