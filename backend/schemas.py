from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class FuelBase(BaseModel):
    pump_id: str
    liters: float
    price_per_liter: float

class FuelCreate(FuelBase):
    pass

class FuelResponse(FuelBase):
    id: int
    amount: float
    timestamp: datetime
    matched: bool
    
    class Config:
        from_attributes = True

class PaymentBase(BaseModel):
    pump_id: str
    amount: float

class PaymentCreate(PaymentBase):
    pass

class PaymentResponse(PaymentBase):
    id: int
    timestamp: datetime
    matched: bool
    
    class Config:
        from_attributes = True

class MatchResponse(BaseModel):
    id: int
    fuel_id: int
    payment_id: int
    confidence_score: float
    timestamp: datetime
    
    class Config:
        from_attributes = True

class PriceUpdate(BaseModel):
    price_per_liter: float

class ReconciliationReport(BaseModel):
    pump_id: str
    total_fuel_amount: float
    total_payment_amount: float
    difference: float
    status: str