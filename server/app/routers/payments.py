from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import Invoice, InvoiceStatus, Booking
from app.schemas.schemas import InvoiceOut
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.post("/create/{booking_id}", response_model=InvoiceOut)
async def create_invoice(booking_id: int, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    result = db.execute(select(Booking).where(Booking.id == booking_id, Booking.user_id == user.id))
    booking = result.scalars().first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    invoice = Invoice(booking_id=booking.id, amount=booking.total_amount, status=InvoiceStatus.unpaid)
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice

@router.post("/pay/{invoice_id}", response_model=InvoiceOut)
async def pay_invoice(invoice_id: int, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    result = db.execute(select(Invoice).where(Invoice.id == invoice_id))
    invoice = result.scalars().first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    invoice.status = InvoiceStatus.paid
    db.commit()
    db.refresh(invoice)
    return invoice

@router.get("/me", response_model=list[InvoiceOut])
async def my_invoices(db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    result = db.execute(select(Booking.id).where(Booking.user_id == user.id))
    booking_ids = [row[0] for row in result.all()]
    if not booking_ids:
        return []
    result2 = db.execute(select(Invoice).where(Invoice.booking_id.in_(booking_ids)))
    return result2.scalars().all()
