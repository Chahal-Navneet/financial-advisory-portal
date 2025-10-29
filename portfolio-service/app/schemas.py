from pydantic import BaseModel, Field
from typing import List, Optional
from decimal import Decimal

class InvestmentCreate(BaseModel):
    symbol: str
    quantity: Decimal
    price: Decimal
    transaction_date: str = Field(..., alias='transactionDate')
    commission: Optional[Decimal] = None

class AssetBase(BaseModel):
    type: str
    symbol: str
    value: Decimal

class AssetCreate(AssetBase):
    pass

class Asset(AssetBase):
    id: int
    portfolio_id: int
    name: Optional[str] = None
    marketValue: Optional[Decimal] = None
    gain: Optional[Decimal] = None
    gainPercent: Optional[float] = None
    costBasis: Optional[Decimal] = None
    fiftyTwoWeekHigh: Optional[Decimal] = None
    fiftyTwoWeekLow: Optional[Decimal] = None

    class Config:
        from_attributes = True

class TransactionBase(BaseModel):
    action: str
    amount: Decimal

class TransactionCreate(TransactionBase):
    pass

class Transaction(TransactionBase):
    id: int
    asset_id: int
    timestamp: str

    class Config:
        orm_mode = True

class PortfolioBase(BaseModel):
    total_value: Decimal
    risk_score: float

class PortfolioCreate(PortfolioBase):
    pass

class Portfolio(PortfolioBase):
    id: int
    user_id: int
    assets: List[Asset] = []

    class Config:
        orm_mode = True
