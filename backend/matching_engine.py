from backend.excel_storage import ExcelStorage
from datetime import timedelta
from typing import Optional, Dict
import pandas as pd

class MatchingEngine:
    def __init__(self, storage: ExcelStorage):
        self.storage = storage
        self.TIME_TOLERANCE_MINUTES = 3
        self.AMOUNT_TOLERANCE = 2  # ₹2 tolerance for rounding
    
    def calculate_expected_amount(self, liters: float, price: float) -> float:
        """Calculate expected amount from liters and price"""
        return round(liters * price, 2)
    
    def find_matching_payment(self, fuel: Dict) -> Optional[Dict]:
        """Find the best matching payment for a fuel entry (SAME PUMP ONLY)"""
        expected_amount = fuel['amount']
        fuel_pump = fuel['pump_id']  # Get the pump from fuel record
        
        # Get unmatched payments
        unmatched_payments = self.storage.get_unmatched_payments()
        
        # Filter by SAME PUMP, time window, and amount tolerance
        fuel_time = fuel['timestamp']
        potential_payments = []
        
        for payment in unmatched_payments:
            # CRITICAL: Only match if same pump!
            if payment['pump_id'] != fuel_pump:
                continue  # Skip different pumps
                
            payment_time = payment['timestamp']
            time_diff = abs((payment_time - fuel_time).total_seconds() / 60)
            amount_diff = abs(payment['amount'] - expected_amount)
            
            if time_diff <= self.TIME_TOLERANCE_MINUTES and amount_diff <= self.AMOUNT_TOLERANCE:
                potential_payments.append((payment, amount_diff, time_diff))
        
        if not potential_payments:
            return None
        
        # Sort by amount difference then time difference
        potential_payments.sort(key=lambda x: (x[1], x[2]))
        return potential_payments[0][0]
    
    def find_matching_fuel(self, payment: Dict) -> Optional[Dict]:
        """Find the best matching fuel for a payment entry (SAME PUMP ONLY)"""
        payment_pump = payment['pump_id']  # Get the pump from payment record
        
        # Get unmatched fuels
        unmatched_fuels = self.storage.get_unmatched_fuels()
        
        # Filter by SAME PUMP, time window, and amount tolerance
        payment_time = payment['timestamp']
        potential_fuels = []
        
        for fuel in unmatched_fuels:
            # CRITICAL: Only match if same pump!
            if fuel['pump_id'] != payment_pump:
                continue  # Skip different pumps
                
            fuel_time = fuel['timestamp']
            time_diff = abs((payment_time - fuel_time).total_seconds() / 60)
            amount_diff = abs(fuel['amount'] - payment['amount'])
            
            if time_diff <= self.TIME_TOLERANCE_MINUTES and amount_diff <= self.AMOUNT_TOLERANCE:
                potential_fuels.append((fuel, amount_diff, time_diff))
        
        if not potential_fuels:
            return None
        
        # Sort by amount difference then time difference
        potential_fuels.sort(key=lambda x: (x[1], x[2]))
        return potential_fuels[0][0]
    
    def match_and_reconcile(self) -> int:
        """Run matching algorithm and return number of matches found"""
        matches_count = 0
        
        # Try to match unmatched fuels first
        unmatched_fuels = self.storage.get_unmatched_fuels()
        
        for fuel in unmatched_fuels:
            matching_payment = self.find_matching_payment(fuel)
            if matching_payment:
                # Calculate confidence score
                amount_diff = abs(matching_payment['amount'] - fuel['amount'])
                time_diff = abs((matching_payment['timestamp'] - fuel['timestamp']).total_seconds() / 60)
                
                confidence = 100.0
                if amount_diff > 0:
                    confidence -= (amount_diff / fuel['amount']) * 50 if fuel['amount'] > 0 else 0
                if time_diff > 1:
                    confidence -= (time_diff / self.TIME_TOLERANCE_MINUTES) * 50
                
                confidence = max(0, min(100, confidence))
                
                # Create match
                self.storage.add_match(fuel['id'], matching_payment['id'], confidence)
                
                # Mark as matched
                self.storage.update_fuel_match_status(fuel['id'], True)
                self.storage.update_payment_match_status(matching_payment['id'], True)
                
                matches_count += 1
        
        return matches_count
    
    def force_match(self, fuel_id: int, payment_id: int) -> bool:
        """Manually force a match between fuel and payment (bypasses pump check)"""
        fuel = self.storage.get_fuel_by_id(fuel_id)
        payment = self.storage.get_payment_by_id(payment_id)
        
        if not fuel or not payment or fuel['matched'] or payment['matched']:
            return False
        
        # Allow force match even for different pumps
        self.storage.add_match(fuel_id, payment_id, 100.0)
        self.storage.update_fuel_match_status(fuel_id, True)
        self.storage.update_payment_match_status(payment_id, True)
        
        return True