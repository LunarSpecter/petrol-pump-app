from sqlalchemy import Column, Integer, Float, String, DateTime, Boolean, ForeignKey
from sqlalchemy.sql import func
from backend.database import Base

class Fuel(Base):
    __tablename__ = "fuels"
    
    id = Column(Integer, primary_key=True, index=True)
    pump_id = Column(String, index=True)
    liters = Column(Float)
    price_per_liter = Column(Float)
    amount = Column(Float)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    matched = Column(Boolean, default=False)

class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    pump_id = Column(String, index=True)
    amount = Column(Float)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    matched = Column(Boolean, default=False)

class Match(Base):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True, index=True)
    fuel_id = Column(Integer, ForeignKey("fuels.id"))
    payment_id = Column(Integer, ForeignKey("payments.id"))
    confidence_score = Column(Float)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

class Setting(Base):
    __tablename__ = "settings"
    
    id = Column(Integer, primary_key=True, index=True)
    current_price_per_liter = Column(Float, default=98.0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())