from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Advisor(Base):
    __tablename__ = "advisors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    specialization = Column(String)
    availability = Column(String)

    appointments = relationship("Appointment", back_populates="advisor")
    messages = relationship("Message", foreign_keys="[Message.receiver_id]", back_populates="receiver")

class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    advisor_id = Column(Integer, ForeignKey("advisors.id"))
    scheduled_time = Column(String)
    status = Column(String)

    advisor = relationship("Advisor", back_populates="appointments")

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, index=True)
    receiver_id = Column(Integer, ForeignKey("advisors.id"))
    content = Column(String)
    timestamp = Column(String)

    receiver = relationship("Advisor", foreign_keys=[receiver_id], back_populates="messages")
