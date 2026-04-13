import pandas as pd
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
import json

class ExcelStorage:
    def __init__(self, excel_path="instance/fuel_system.xlsx"):
        self.excel_path = excel_path
        # Ensure instance directory exists
        os.makedirs("instance", exist_ok=True)
        self.ensure_excel_file()
    
    def ensure_excel_file(self):
        """Create Excel file with necessary sheets if it doesn't exist"""
        if not os.path.exists(self.excel_path):
            print(f"Creating new Excel file at {self.excel_path}")
            with pd.ExcelWriter(self.excel_path, engine='openpyxl') as writer:
                # Create empty DataFrames for each sheet
                fuels_df = pd.DataFrame(columns=['id', 'pump_id', 'liters', 'price_per_liter', 'amount', 'timestamp', 'matched'])
                fuels_df.to_excel(writer, sheet_name='fuels', index=False)
                
                payments_df = pd.DataFrame(columns=['id', 'pump_id', 'amount', 'timestamp', 'matched'])
                payments_df.to_excel(writer, sheet_name='payments', index=False)
                
                matches_df = pd.DataFrame(columns=['id', 'fuel_id', 'payment_id', 'confidence_score', 'timestamp'])
                matches_df.to_excel(writer, sheet_name='matches', index=False)
                
                settings_df = pd.DataFrame([{
                    'id': 1,
                    'current_price': 98.0,
                    'updated_at': datetime.now()
                }])
                settings_df.to_excel(writer, sheet_name='settings', index=False)
                
                # New sheet for reconciliation history
                reconciliation_df = pd.DataFrame(columns=['id', 'pump_id', 'total_fuel_amount', 'total_payment_amount', 'difference', 'status', 'timestamp'])
                reconciliation_df.to_excel(writer, sheet_name='reconciliation_history', index=False)
            
            print("Excel file created successfully")
    
    def get_next_id(self, sheet_name: str) -> int:
        """Get next available ID for a sheet"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name=sheet_name)
            if df.empty or 'id' not in df.columns:
                return 1
            return int(df['id'].max()) + 1
        except Exception as e:
            print(f"Error getting next id for {sheet_name}: {e}")
            return 1
    
    # Fuel operations
    def add_fuel(self, pump_id: str, liters: float, price_per_liter: float, amount: float) -> Dict:
        """Add a fuel record"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='fuels')
            new_id = self.get_next_id('fuels')
            
            new_record = {
                'id': new_id,
                'pump_id': pump_id,
                'liters': liters,
                'price_per_liter': price_per_liter,
                'amount': amount,
                'timestamp': datetime.now(),
                'matched': False
            }
            
            # Convert timestamp to string for Excel
            new_record['timestamp'] = new_record['timestamp'].isoformat()
            
            df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
            
            with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name='fuels', index=False)
            
            # Return with datetime object for API
            new_record['timestamp'] = datetime.now()
            return new_record
        except Exception as e:
            print(f"Error adding fuel: {e}")
            raise e
    
    def delete_fuel(self, fuel_id: int) -> bool:
        """Delete a fuel record by ID"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='fuels')
            initial_length = len(df)
            df = df[df['id'] != fuel_id]
            
            if len(df) < initial_length:
                with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                    df.to_excel(writer, sheet_name='fuels', index=False)
                return True
            return False
        except Exception as e:
            print(f"Error deleting fuel: {e}")
            return False
    
    def get_all_fuels(self) -> List[Dict]:
        """Get all fuel records"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='fuels')
            if df.empty:
                return []
            
            # Convert timestamp string back to datetime
            records = df.to_dict('records')
            for record in records:
                if 'timestamp' in record and isinstance(record['timestamp'], str):
                    record['timestamp'] = datetime.fromisoformat(record['timestamp'])
            return records
        except Exception as e:
            print(f"Error getting fuels: {e}")
            return []
    
    def get_unmatched_fuels(self) -> List[Dict]:
        """Get unmatched fuel records"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='fuels')
            if df.empty:
                return []
            
            unmatched = df[df['matched'] == False] if 'matched' in df.columns else df
            records = unmatched.to_dict('records')
            for record in records:
                if 'timestamp' in record and isinstance(record['timestamp'], str):
                    record['timestamp'] = datetime.fromisoformat(record['timestamp'])
            return records
        except Exception as e:
            print(f"Error getting unmatched fuels: {e}")
            return []
    
    def update_fuel_match_status(self, fuel_id: int, matched: bool = True):
        """Update fuel match status"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='fuels')
            df.loc[df['id'] == fuel_id, 'matched'] = matched
            
            with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name='fuels', index=False)
        except Exception as e:
            print(f"Error updating fuel status: {e}")
    
    def get_fuel_by_id(self, fuel_id: int) -> Optional[Dict]:
        """Get fuel record by ID"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='fuels')
            fuel = df[df['id'] == fuel_id]
            if fuel.empty:
                return None
            record = fuel.to_dict('records')[0]
            if 'timestamp' in record and isinstance(record['timestamp'], str):
                record['timestamp'] = datetime.fromisoformat(record['timestamp'])
            return record
        except Exception as e:
            print(f"Error getting fuel by id: {e}")
            return None
    
    # Payment operations
    def add_payment(self, pump_id: str, amount: float) -> Dict:
        """Add a payment record"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='payments')
            new_id = self.get_next_id('payments')
            
            new_record = {
                'id': new_id,
                'pump_id': pump_id,
                'amount': amount,
                'timestamp': datetime.now(),
                'matched': False
            }
            
            # Convert timestamp to string for Excel
            new_record['timestamp'] = new_record['timestamp'].isoformat()
            
            df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
            
            with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name='payments', index=False)
            
            # Return with datetime object for API
            new_record['timestamp'] = datetime.now()
            return new_record
        except Exception as e:
            print(f"Error adding payment: {e}")
            raise e
    
    def delete_payment(self, payment_id: int) -> bool:
        """Delete a payment record by ID"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='payments')
            initial_length = len(df)
            df = df[df['id'] != payment_id]
            
            if len(df) < initial_length:
                with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                    df.to_excel(writer, sheet_name='payments', index=False)
                return True
            return False
        except Exception as e:
            print(f"Error deleting payment: {e}")
            return False
    
    def delete_match(self, match_id: int) -> bool:
        """Delete a match record by ID"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='matches')
            initial_length = len(df)
            df = df[df['id'] != match_id]
            
            if len(df) < initial_length:
                with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                    df.to_excel(writer, sheet_name='matches', index=False)
                return True
            return False
        except Exception as e:
            print(f"Error deleting match: {e}")
            return False
    
    def get_settlement_report(self) -> Dict:
        """Calculate settlement amounts needed between pumps based on ALL transactions"""
        try:
            fuels_df = pd.read_excel(self.excel_path, sheet_name='fuels')
            payments_df = pd.read_excel(self.excel_path, sheet_name='payments')
            
            pumps = ["Pump 1", "Pump 2", "Pump 3"]
            pump_balances = {}
            
            # Calculate net balance for each pump using ALL transactions (not just matched)
            for pump in pumps:
                # Get ALL fuel records for this pump (regardless of matched status)
                pump_fuels = fuels_df[fuels_df['pump_id'] == pump] if not fuels_df.empty else pd.DataFrame()
                # Get ALL payment records for this pump (regardless of matched status)
                pump_payments = payments_df[payments_df['pump_id'] == pump] if not payments_df.empty else pd.DataFrame()
                
                total_fuel = pump_fuels['amount'].sum() if not pump_fuels.empty else 0
                total_payment = pump_payments['amount'].sum() if not pump_payments.empty else 0
                
                # Positive balance = pump needs to collect money (more fuel sold than payments received)
                # Negative balance = pump has overpaid (more payments received than fuel sold)
                balance = total_fuel - total_payment
                pump_balances[pump] = balance
            
            # Calculate settlements
            settlements = []
            
            # Create lists of pumps that owe money and pumps that are owed money
            pumps_owing = []  # Positive balance - needs to collect (others owe them)
            pumps_owed = []   # Negative balance - overpaid (they owe others)
            
            for pump, balance in pump_balances.items():
                if balance > 0:
                    pumps_owing.append({"pump": pump, "amount": balance})
                elif balance < 0:
                    pumps_owed.append({"pump": pump, "amount": abs(balance)})
            
            # Calculate settlements between pumps
            for owing in pumps_owing:
                remaining_owing = owing["amount"]
                for owed in pumps_owed:
                    if remaining_owing <= 0:
                        break
                    if owed["amount"] <= 0:
                        continue
                    
                    transfer_amount = min(remaining_owing, owed["amount"])
                    if transfer_amount > 0:
                        settlements.append({
                            "from_pump": owed["pump"],  # Overpaid pump pays the underpaid pump
                            "to_pump": owing["pump"],   # Underpaid pump receives money
                            "amount": round(transfer_amount, 2),
                            "reason": f"{owed['pump']} received ₹{transfer_amount} from customers but fuel was sold by {owing['pump']}"
                        })
                        remaining_owing -= transfer_amount
                        owed["amount"] -= transfer_amount
            
            # Calculate totals
            total_to_collect = sum(p["amount"] for p in pumps_owing)
            total_to_pay = sum(p["amount"] for p in pumps_owed)
            
            # Determine overall status
            if total_to_collect == 0 and total_to_pay == 0:
                overall_status = "✅ All pumps are balanced! No transfers needed."
                status_color = "green"
            else:
                overall_status = f"💰 Need to transfer ₹{total_to_collect} between pumps to balance all accounts"
                status_color = "orange"
            
            return {
                "pump_balances": pump_balances,
                "settlements": settlements,
                "total_to_collect": round(total_to_collect, 2),
                "total_to_pay": round(total_to_pay, 2),
                "overall_status": overall_status,
                "status_color": status_color
            }
        
        except Exception as e:
            print(f"Error getting settlement report: {e}")
            return {
                "pump_balances": {},
                "settlements": [],
                "total_to_collect": 0,
                "total_to_pay": 0,
                "overall_status": "Error calculating settlements",
                "status_color": "red"
            }
    def get_all_payments(self) -> List[Dict]:
        """Get all payment records"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='payments')
            if df.empty:
                return []
            
            records = df.to_dict('records')
            for record in records:
                if 'timestamp' in record and isinstance(record['timestamp'], str):
                    record['timestamp'] = datetime.fromisoformat(record['timestamp'])
            return records
        except Exception as e:
            print(f"Error getting payments: {e}")
            return []
    
    def get_unmatched_payments(self) -> List[Dict]:
        """Get unmatched payment records"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='payments')
            if df.empty:
                return []
            
            unmatched = df[df['matched'] == False] if 'matched' in df.columns else df
            records = unmatched.to_dict('records')
            for record in records:
                if 'timestamp' in record and isinstance(record['timestamp'], str):
                    record['timestamp'] = datetime.fromisoformat(record['timestamp'])
            return records
        except Exception as e:
            print(f"Error getting unmatched payments: {e}")
            return []
    
    def update_payment_match_status(self, payment_id: int, matched: bool = True):
        """Update payment match status"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='payments')
            df.loc[df['id'] == payment_id, 'matched'] = matched
            
            with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name='payments', index=False)
        except Exception as e:
            print(f"Error updating payment status: {e}")
    
    def get_payment_by_id(self, payment_id: int) -> Optional[Dict]:
        """Get payment record by ID"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='payments')
            payment = df[df['id'] == payment_id]
            if payment.empty:
                return None
            record = payment.to_dict('records')[0]
            if 'timestamp' in record and isinstance(record['timestamp'], str):
                record['timestamp'] = datetime.fromisoformat(record['timestamp'])
            return record
        except Exception as e:
            print(f"Error getting payment by id: {e}")
            return None
    
    # Match operations
    def add_match(self, fuel_id: int, payment_id: int, confidence_score: float) -> Dict:
        """Add a match record"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='matches')
            new_id = self.get_next_id('matches')
            
            new_record = {
                'id': new_id,
                'fuel_id': fuel_id,
                'payment_id': payment_id,
                'confidence_score': confidence_score,
                'timestamp': datetime.now()
            }
            
            # Convert timestamp to string for Excel
            new_record['timestamp'] = new_record['timestamp'].isoformat()
            
            df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
            
            with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name='matches', index=False)
            
            # Return with datetime object for API
            new_record['timestamp'] = datetime.now()
            return new_record
        except Exception as e:
            print(f"Error adding match: {e}")
            raise e
    
    def get_all_matches(self) -> List[Dict]:
        """Get all match records"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='matches')
            if df.empty:
                return []
            
            records = df.to_dict('records')
            for record in records:
                if 'timestamp' in record and isinstance(record['timestamp'], str):
                    record['timestamp'] = datetime.fromisoformat(record['timestamp'])
            return records
        except Exception as e:
            print(f"Error getting matches: {e}")
            return []
    
    # Settings operations
    def get_current_price(self) -> float:
        """Get current fuel price"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='settings')
            if df.empty:
                return 98.0
            return float(df.iloc[0]['current_price'])
        except Exception as e:
            print(f"Error getting price: {e}")
            return 98.0
    
    def update_current_price(self, price: float):
        """Update current fuel price"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='settings')
            if df.empty:
                df = pd.DataFrame([{'id': 1, 'current_price': price, 'updated_at': datetime.now().isoformat()}])
            else:
                df.loc[0, 'current_price'] = price
                df.loc[0, 'updated_at'] = datetime.now().isoformat()
            
            with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name='settings', index=False)
        except Exception as e:
            print(f"Error updating price: {e}")
            raise e
    
    # Reconciliation operations
    def save_reconciliation(self, reports: List[Dict]):
        """Save reconciliation report to history"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='reconciliation_history')
            new_id = self.get_next_id('reconciliation_history')
            
            for report in reports:
                new_record = {
                    'id': new_id,
                    'pump_id': report['pump_id'],
                    'total_fuel_amount': report['total_fuel_amount'],
                    'total_payment_amount': report['total_payment_amount'],
                    'difference': report['difference'],
                    'status': report['status'],
                    'timestamp': datetime.now().isoformat()
                }
                df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
                new_id += 1
            
            with pd.ExcelWriter(self.excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name='reconciliation_history', index=False)
        except Exception as e:
            print(f"Error saving reconciliation: {e}")
    
    def get_reconciliation_history(self) -> List[Dict]:
        """Get reconciliation history"""
        try:
            df = pd.read_excel(self.excel_path, sheet_name='reconciliation_history')
            if df.empty:
                return []
            return df.to_dict('records')
        except Exception as e:
            print(f"Error getting reconciliation history: {e}")
            return []
    
    # Statistics
    def get_statistics(self) -> Dict:
        """Get system statistics"""
        try:
            fuels_df = pd.read_excel(self.excel_path, sheet_name='fuels')
            payments_df = pd.read_excel(self.excel_path, sheet_name='payments')
            matches_df = pd.read_excel(self.excel_path, sheet_name='matches')
            
            total_fuels = len(fuels_df) if not fuels_df.empty else 0
            total_payments = len(payments_df) if not payments_df.empty else 0
            total_matches = len(matches_df) if not matches_df.empty else 0
            
            matched_fuels = len(fuels_df[fuels_df['matched'] == True]) if not fuels_df.empty and 'matched' in fuels_df.columns else 0
            matched_payments = len(payments_df[payments_df['matched'] == True]) if not payments_df.empty and 'matched' in payments_df.columns else 0
            
            return {
                "total_fuels": total_fuels,
                "total_payments": total_payments,
                "total_matches": total_matches,
                "matched_fuels": matched_fuels,
                "matched_payments": matched_payments,
                "unmatched_fuels": total_fuels - matched_fuels,
                "unmatched_payments": total_payments - matched_payments
            }
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {
                "total_fuels": 0,
                "total_payments": 0,
                "total_matches": 0,
                "matched_fuels": 0,
                "matched_payments": 0,
                "unmatched_fuels": 0,
                "unmatched_payments": 0
            }
    
    def get_reconciliation(self) -> List[Dict]:
        """Get current reconciliation report per pump"""
        try:
            fuels_df = pd.read_excel(self.excel_path, sheet_name='fuels')
            payments_df = pd.read_excel(self.excel_path, sheet_name='payments')
            
            pumps = ["Pump 1", "Pump 2", "Pump 3"]
            reports = []
            
            for pump in pumps:
                # Get ALL fuel records for this pump
                pump_fuels = fuels_df[fuels_df['pump_id'] == pump] if not fuels_df.empty else pd.DataFrame()
                # Get ALL payment records for this pump
                pump_payments = payments_df[payments_df['pump_id'] == pump] if not payments_df.empty else pd.DataFrame()
                
                total_fuel_sum = pump_fuels['amount'].sum() if not pump_fuels.empty else 0
                total_payment_sum = pump_payments['amount'].sum() if not pump_payments.empty else 0
                
                difference = total_fuel_sum - total_payment_sum
                
                if difference > 0:
                    status = "Money to Collect"
                    difference_text = f"₹{abs(difference)} (To Collect)"
                elif difference < 0:
                    status = "Overpaid"
                    difference_text = f"₹{abs(difference)} (Overpaid)"
                else:
                    status = "Balanced"
                    difference_text = "₹0 (Balanced)"
                
                reports.append({
                    "pump_id": pump,
                    "total_fuel_amount": round(float(total_fuel_sum), 2),
                    "total_payment_amount": round(float(total_payment_sum), 2),
                    "difference": round(float(difference), 2),
                    "difference_text": difference_text,
                    "status": status
                })
            
            return reports
        except Exception as e:
            print(f"Error getting reconciliation: {e}")
            return []