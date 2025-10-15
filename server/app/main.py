from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, locations, slots, bookings, access, payments, reports

app = FastAPI(title="Parking Management System Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"]) 
app.include_router(locations.router, prefix="/locations", tags=["locations"]) 
app.include_router(slots.router, prefix="/slots", tags=["slots"]) 
app.include_router(bookings.router, prefix="/bookings", tags=["bookings"]) 
app.include_router(access.router, prefix="/access", tags=["access"]) 
app.include_router(payments.router, prefix="/payments", tags=["payments"]) 
app.include_router(reports.router, prefix="/reports", tags=["reports"]) 

@app.get("/")
def health():
    return {"status": "ok"}
