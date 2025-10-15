import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship

from app.core.database import Base

class UserRole(str, enum.Enum):
    admin = "admin"
    operator = "operator"
    user = "user"
    security = "security"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=True)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.user, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    vehicles = relationship("Vehicle", back_populates="owner")

class Vehicle(Base):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    plate_number = Column(String, unique=True, index=True, nullable=False)
    make = Column(String, nullable=True)
    color = Column(String, nullable=True)

    owner = relationship("User", back_populates="vehicles")

class Location(Base):
    __tablename__ = "locations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    address = Column(String, nullable=True)

class SlotType(str, enum.Enum):
    regular = "regular"
    ev = "ev"
    disabled = "disabled"
    vip = "vip"
    visitor = "visitor"

class SlotStatus(str, enum.Enum):
    available = "available"
    reserved = "reserved"
    occupied = "occupied"
    maintenance = "maintenance"

class Slot(Base):
    __tablename__ = "slots"
    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    code = Column(String, nullable=False)  # e.g., B12
    level = Column(String, nullable=True)  # e.g., B2
    section = Column(String, nullable=True)  # e.g., East
    slot_type = Column(Enum(SlotType), default=SlotType.regular, nullable=False)
    status = Column(Enum(SlotStatus), default=SlotStatus.available, nullable=False)
    size = Column(String, nullable=True)  # small/medium/large
    has_qr = Column(Boolean, default=False)

class BookingStatus(str, enum.Enum):
    active = "active"
    completed = "completed"
    cancelled = "cancelled"
    no_show = "no_show"

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)
    slot_id = Column(Integer, ForeignKey("slots.id"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    status = Column(Enum(BookingStatus), default=BookingStatus.active, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    total_amount = Column(Float, default=0.0)

class AccessEventType(str, enum.Enum):
    entry = "entry"
    exit = "exit"

class AccessEvent(Base):
    __tablename__ = "access_events"
    id = Column(Integer, primary_key=True, index=True)
    slot_id = Column(Integer, ForeignKey("slots.id"), nullable=False)
    vehicle_plate = Column(String, nullable=False)
    event_type = Column(Enum(AccessEventType), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

class InvoiceStatus(str, enum.Enum):
    paid = "paid"
    unpaid = "unpaid"
    refunded = "refunded"

class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(Enum(InvoiceStatus), default=InvoiceStatus.unpaid, nullable=False)
    issued_at = Column(DateTime, default=datetime.utcnow)

