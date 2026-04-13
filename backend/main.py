from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List, Dict
import os

from backend.excel_storage import ExcelStorage
from backend import schemas, matching_engine

app = FastAPI(title="Fuel Payment Reconciliation System")

# Initialize Excel storage
storage = ExcelStorage()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (frontend)
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")
    
    @app.get("/")
    async def serve_frontend():
        return FileResponse(os.path.join(frontend_path, "index.html"))
    
    @app.get("/{filename}")
    async def serve_static(filename: str):
        file_path = os.path.join(frontend_path, filename)
        if os.path.exists(file_path):
            return FileResponse(file_path)
        raise HTTPException(status_code=404, detail="File not found")

# Fuel endpoints
@app.post("/fuels/", response_model=schemas.FuelResponse)
def create_fuel(fuel: schemas.FuelCreate):
    """Record a new fuel dispensing event"""
    amount = fuel.liters * fuel.price_per_liter
    db_fuel = storage.add_fuel(
        pump_id=fuel.pump_id,
        liters=fuel.liters,
        price_per_liter=fuel.price_per_liter,
        amount=round(amount, 2)
    )
    
    # Run matching after each new entry
    engine = matching_engine.MatchingEngine(storage)
    engine.match_and_reconcile()
    
    return db_fuel

@app.delete("/fuels/{fuel_id}")
def delete_fuel(fuel_id: int):
    """Delete a fuel record"""
    success = storage.delete_fuel(fuel_id)
    if not success:
        raise HTTPException(status_code=404, detail="Fuel record not found")
    
    # Re-run matching to update matches
    engine = matching_engine.MatchingEngine(storage)
    engine.match_and_reconcile()
    
    return {"message": "Fuel record deleted successfully"}

@app.get("/fuels/", response_model=List[schemas.FuelResponse])
def get_fuels():
    """Get all fuel entries"""
    fuels = storage.get_all_fuels()
    return fuels

# Payment endpoints
@app.post("/payments/", response_model=schemas.PaymentResponse)
def create_payment(payment: schemas.PaymentCreate):
    """Record a new payment transaction"""
    db_payment = storage.add_payment(
        pump_id=payment.pump_id,
        amount=payment.amount
    )
    
    # Run matching after each new entry
    engine = matching_engine.MatchingEngine(storage)
    engine.match_and_reconcile()
    
    return db_payment

@app.delete("/payments/{payment_id}")
def delete_payment(payment_id: int):
    """Delete a payment record"""
    success = storage.delete_payment(payment_id)
    if not success:
        raise HTTPException(status_code=404, detail="Payment record not found")
    
    # Re-run matching to update matches
    engine = matching_engine.MatchingEngine(storage)
    engine.match_and_reconcile()
    
    return {"message": "Payment record deleted successfully"}

@app.get("/payments/", response_model=List[schemas.PaymentResponse])
def get_payments():
    """Get all payment entries"""
    payments = storage.get_all_payments()
    return payments

# Match endpoints
@app.delete("/matches/{match_id}")
def delete_match(match_id: int):
    """Delete a match record"""
    success = storage.delete_match(match_id)
    if not success:
        raise HTTPException(status_code=404, detail="Match record not found")
    return {"message": "Match record deleted successfully"}

# Price management
@app.get("/price/")
def get_current_price():
    """Get current fuel price per liter"""
    price = storage.get_current_price()
    return {"price_per_liter": price}

@app.put("/price/")
def update_price(price_update: schemas.PriceUpdate):
    """Update fuel price per liter"""
    storage.update_current_price(price_update.price_per_liter)
    return {"message": "Price updated successfully", "price_per_liter": price_update.price_per_liter}

# Matching endpoints
@app.post("/match/run")
def run_matching():
    """Manually trigger matching algorithm"""
    engine = matching_engine.MatchingEngine(storage)
    matches_count = engine.match_and_reconcile()
    return {"matches_found": matches_count}

@app.post("/match/force/{fuel_id}/{payment_id}")
def force_match(fuel_id: int, payment_id: int):
    """Force a manual match between fuel and payment"""
    engine = matching_engine.MatchingEngine(storage)
    success = engine.force_match(fuel_id, payment_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot match these entries")
    return {"message": "Force match successful"}

@app.get("/matches/")
def get_matches():
    """Get all matches"""
    matches = storage.get_all_matches()
    return matches

# Reconciliation reports
@app.get("/reconciliation/")
def get_reconciliation():
    """Get reconciliation report per pump"""
    reports = storage.get_reconciliation()
    # Save to history
    storage.save_reconciliation(reports)
    return reports

@app.get("/reconciliation/history")
def get_reconciliation_history():
    """Get reconciliation history"""
    return storage.get_reconciliation_history()

@app.get("/unmatched/")
def get_unmatched():
    """Get all unmatched entries"""
    unmatched_fuels = storage.get_unmatched_fuels()
    unmatched_payments = storage.get_unmatched_payments()
    
    # Convert datetime objects to string for JSON serialization
    for fuel in unmatched_fuels:
        if 'timestamp' in fuel:
            fuel['timestamp'] = fuel['timestamp'].isoformat()
    
    for payment in unmatched_payments:
        if 'timestamp' in payment:
            payment['timestamp'] = payment['timestamp'].isoformat()
    
    return {
        "unmatched_fuels": unmatched_fuels,
        "unmatched_payments": unmatched_payments
    }

@app.get("/statistics/")
def get_statistics():
    """Get system statistics"""
    return storage.get_statistics()

@app.get("/settlement/")
def get_settlement():
    """Get settlement report showing how much money needs to be transferred"""
    return storage.get_settlement_report()