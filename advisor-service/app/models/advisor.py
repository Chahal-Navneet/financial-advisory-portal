from pydantic import BaseModel
from typing import List, Optional

class Advisor(BaseModel):
    id: int
    name: str
    specialization: str
    availability: str

    class Config:
        orm_mode = True

class Appointment(BaseModel):
    id: int
    user_id: int
    advisor_id: int
    scheduled_time: str
    status: str

    class Config:
        orm_mode = True

class Message(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    content: str
    timestamp: str

    class Config:
        orm_mode = True