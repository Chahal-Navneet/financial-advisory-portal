from pydantic import BaseModel
from sqlalchemy import Boolean, Column, Integer, String
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    name = Column(String)
    role = Column(String, default="user")
    
class UserBase(BaseModel):
    email: str

class UserCreate(UserBase):
    password: str
    name: str

class UserUpdate(UserBase):
    name: str

class UserInDB(UserBase):
    id: int
    is_active: bool
    name: str
    role: str

    class Config:
        orm_mode = True
