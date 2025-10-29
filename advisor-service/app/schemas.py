from pydantic import BaseModel
from typing import List

class AdvisorBase(BaseModel):
    name: str
    specialization: str
    availability: str

class AdvisorCreate(AdvisorBase):
    pass

class Advisor(AdvisorBase):
    id: int

    class Config:
        orm_mode = True

class AppointmentBase(BaseModel):
    user_id: int
    advisor_id: int
    scheduled_time: str
    status: str

class AppointmentCreate(AppointmentBase):
    pass

class Appointment(AppointmentBase):
    id: int

    class Config:
        orm_mode = True

class MessageBase(BaseModel):
    sender_id: int
    receiver_id: int
    content: str

class MessageCreate(MessageBase):
    pass

class Message(MessageBase):
    id: int
    timestamp: str

    class Config:
        orm_mode = True
