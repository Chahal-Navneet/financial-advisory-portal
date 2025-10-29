from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.services import user_service
from app.models import user as user_model
from app.database import SessionLocal
from app.security import create_access_token

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/users/register", response_model=user_model.UserInDB)
def register_user(user: user_model.UserCreate, db: Session = Depends(get_db)):
    db_user = user_service.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return user_service.create_user(db=db, user=user)

from fastapi.security import OAuth2PasswordRequestForm

@router.post("/users/login")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = user_service.authenticate_user(db, email=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer", "user": user}

@router.put("/users/{user_id}", response_model=user_model.UserInDB)
def update_user_profile(user_id: int, user: user_model.UserUpdate, db: Session = Depends(get_db)):
    # Add authentication check here to ensure user can only update their own profile
    return user_service.update_user(db=db, user_id=user_id, user_update=user)
