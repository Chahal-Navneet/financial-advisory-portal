from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..services import advisor_service
from .. import schemas
from ..database import get_db

router = APIRouter()

@router.get("/advisors", response_model=List[schemas.Advisor])
def get_advisors(db: Session = Depends(get_db)):
    return advisor_service.get_all_advisors(db)

@router.post("/appointments", response_model=schemas.Appointment)
def book_appointment(appointment: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    return advisor_service.create_appointment(db, appointment=appointment)

@router.post("/messages", response_model=schemas.Message)
def send_message(message: schemas.MessageCreate, db: Session = Depends(get_db)):
    return advisor_service.create_message(db, message=message)