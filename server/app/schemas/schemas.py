from datetime import datetime
from typing import Optional
from enum import Enum
from pydantic import BaseModel, EmailStr, ConfigDict

class UserRole(str, Enum):
    admin = "admin"
    operator = "operator"
    user = "user"
    security = "security"

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role: Optional[UserRole] = None

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    role: UserRole
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class VehicleCreate(BaseModel):
    plate_number: str
    make: Optional[str] = None
    color: Optional[str] = None

class VehicleOut(BaseModel):
    id: int
    plate_number: str
    make: Optional[str]
    color: Optional[str]
    model_config = ConfigDict(from_attributes=True)

class LocationCreate(BaseModel):
    name: str
    address: Optional[str] = None

class LocationOut(BaseModel):
    id: int
    name: str
    address: Optional[str]
    model_config = ConfigDict(from_attributes=True)

class SlotType(str, Enum):
    regular = "regular"
    ev = "ev"
    disabled = "disabled"
    vip = "vip"
    visitor = "visitor"

class SlotStatus(str, Enum):
    available = "available"
    reserved = "reserved"
    occupied = "occupied"
    maintenance = "maintenance"

class SlotCreate(BaseModel):
    location_id: int
    code: str
    level: Optional[str] = None
    section: Optional[str] = None
    slot_type: SlotType = SlotType.regular
    size: Optional[str] = None
    has_qr: bool = False

class SlotOut(BaseModel):
    id: int
    location_id: int
    code: str
    level: Optional[str]
    section: Optional[str]
    slot_type: SlotType
    status: SlotStatus
    size: Optional[str]
    has_qr: bool
    model_config = ConfigDict(from_attributes=True)

class BookingStatus(str, Enum):
    active = "active"
    completed = "completed"
    cancelled = "cancelled"
    no_show = "no_show"

class BookingCreate(BaseModel):
    slot_id: int
    vehicle_id: Optional[int] = None
    start_time: datetime
    end_time: datetime

class BookingOut(BaseModel):
    id: int
    user_id: int
    vehicle_id: Optional[int]
    slot_id: int
    start_time: datetime
    end_time: datetime
    status: BookingStatus
    total_amount: float
    model_config = ConfigDict(from_attributes=True)

class AccessEventType(str, Enum):
    entry = "entry"
    exit = "exit"

class AccessEventCreate(BaseModel):
    slot_id: int
    vehicle_plate: str
    event_type: AccessEventType

class AccessEventOut(BaseModel):
    id: int
    slot_id: int
    vehicle_plate: str
    event_type: AccessEventType
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)

class InvoiceStatus(str, Enum):
    paid = "paid"
    unpaid = "unpaid"
    refunded = "refunded"

class InvoiceOut(BaseModel):
    id: int
    booking_id: int
    amount: float
    status: InvoiceStatus
    model_config = ConfigDict(from_attributes=True)
