from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal

class Asset(BaseModel):
    id: int
    portfolio_id: int
    type: str
    symbol: str
    value: Decimal
    
    class Config:
        orm_mode = True

class Transaction(BaseModel):
    id: int
    asset_id: int
    action: str
    amount: Decimal
    timestamp: str

    class Config:
        orm_mode = True

class Portfolio(BaseModel):
    id: int
    user_id: int
    total_value: Decimal
    risk_score: float
    assets: List[Asset] = []

    class Config:
        orm_mode = True