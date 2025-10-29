from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..services import portfolio_service
from .. import schemas
from ..database import get_db

router = APIRouter()

@router.get("/portfolio/{user_id}", response_model=schemas.Portfolio)
async def get_portfolio(user_id: int, db: Session = Depends(get_db)):
    db_portfolio = await portfolio_service.get_enriched_user_portfolio(db, user_id=user_id)
    if db_portfolio is None:
        # If no portfolio, create one
        return portfolio_service.create_user_portfolio(db=db, user_id=user_id)
    return db_portfolio

@router.post("/portfolio/{user_id}/assets", response_model=schemas.Asset)
def add_asset_to_portfolio(user_id: int, investment: schemas.InvestmentCreate, db: Session = Depends(get_db)):
    db_portfolio = portfolio_service.get_user_portfolio(db, user_id=user_id)
    if db_portfolio is None:
        db_portfolio = portfolio_service.create_user_portfolio(db=db, user_id=user_id)
    
    # Convert InvestmentCreate to AssetCreate
    asset_create = schemas.AssetCreate(
        symbol=investment.symbol,
        value=investment.quantity * investment.price,
        type='stock'  # Assuming type is stock for now
    )
    
    return portfolio_service.add_asset(db, asset=asset_create, portfolio_id=db_portfolio.id)
