from sqlalchemy.orm import Session
from .. import models, schemas
import httpx
import os
from decimal import Decimal

ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")

def get_user_portfolio(db: Session, user_id: int):
    return db.query(models.Portfolio).filter(models.Portfolio.user_id == user_id).first()

def create_user_portfolio(db: Session, user_id: int):
    new_portfolio = models.Portfolio(user_id=user_id, total_value=0, risk_score=0)
    db.add(new_portfolio)
    db.commit()
    db.refresh(new_portfolio)
    return new_portfolio

def add_asset(db: Session, asset: schemas.AssetCreate, portfolio_id: int):
    db_asset = models.Asset(**asset.dict(), portfolio_id=portfolio_id)
    db.add(db_asset)
    db.commit()
    db.refresh(db_asset)
    return db_asset

async def get_enriched_user_portfolio(db: Session, user_id: int):
    portfolio = get_user_portfolio(db, user_id)
    if not portfolio:
        return None

    async with httpx.AsyncClient() as client:
        for asset in portfolio.assets:
            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": asset.symbol,
                "apikey": ALPHA_VANTAGE_API_KEY,
            }
            try:
                response = await client.get("https://www.alphavantage.co/query", params=params)
                response.raise_for_status()
                data = response.json().get('Global Quote', {})

                if data:
                    asset.name = data.get('01. symbol')
                    current_price = Decimal(data.get('05. price', '0'))
                    asset.marketValue = asset.quantity * current_price
                    asset.costBasis = asset.value # Assuming 'value' is the purchase price
                    asset.gain = asset.marketValue - asset.costBasis
                    if asset.costBasis > 0:
                        asset.gainPercent = float((asset.gain / asset.costBasis) * 100)
                    else:
                        asset.gainPercent = 0.0
                    
                    # These are not directly available in GLOBAL_QUOTE, would need more API calls
                    # or a different endpoint. Using placeholders for now.
                    asset.fiftyTwoWeekHigh = Decimal(data.get('52 week high', '0'))
                    asset.fiftyTwoWeekLow = Decimal(data.get('52 week low', '0'))

            except httpx.HTTPStatusError:
                # Handle error, maybe log it
                pass
            except (KeyError, TypeError):
                # Handle parsing error
                pass
    
    # Recalculate total portfolio value
    portfolio.total_value = sum(a.marketValue for a in portfolio.assets if a.marketValue is not None)
    db.commit()
    db.refresh(portfolio)

    return portfolio
