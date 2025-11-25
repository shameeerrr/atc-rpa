"""
Data processing and transformation pipeline
"""
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import re

logger = logging.getLogger(__name__)


class DataProcessor:
    """Process, clean, and validate extracted data"""
    
    def process_extracted_data(self, raw_data: Dict[str, Any], extraction_type: str) -> Dict[str, Any]:
        """Process and transform extracted data"""
        processed = {
            "user_profiles": [],
            "transactions": [],
            "additional_data": {}
        }
        
        try:
            if extraction_type == "user_profiles":
                processed["user_profiles"] = self._process_user_profiles(
                    raw_data.get("user_profiles", [])
                )
            elif extraction_type == "financial_data":
                processed["transactions"] = self._process_transactions(
                    raw_data.get("transactions", [])
                )
            elif extraction_type == "product_catalog":
                processed["additional_data"]["products"] = self._process_products(
                    raw_data.get("additional_data", {}).get("products", [])
                )
            
            return processed
            
        except Exception as e:
            logger.error(f"Data processing error: {str(e)}")
            raise
    
    def _process_user_profiles(self, profiles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process and validate user profiles"""
        processed_profiles = []
        
        for profile in profiles:
            try:
                processed = {}
                
                # User ID
                processed["user_id"] = self._clean_string(profile.get("user_id", ""))
                
                # Personal info
                personal_info = profile.get("personal_info", {})
                processed["personal_info"] = {
                    "full_name": self._clean_string(personal_info.get("full_name")),
                    "email": self._validate_email(personal_info.get("email")),
                    "phone": self._clean_phone(personal_info.get("phone")),
                    "registration_date": self._parse_date(personal_info.get("registration_date"))
                }
                
                # Account details
                account_details = profile.get("account_details", {})
                processed["account_details"] = {
                    "account_number": self._clean_string(account_details.get("account_number")),
                    "account_type": self._clean_string(account_details.get("account_type")),
                    "status": self._clean_string(account_details.get("status")),
                    "last_login": self._parse_datetime(account_details.get("last_login"))
                }
                
                # Additional fields
                processed["preferences"] = profile.get("preferences", {})
                processed["activity_logs"] = profile.get("activity_logs", [])
                processed["subscription_details"] = profile.get("subscription_details", {})
                
                processed_profiles.append(processed)
                
            except Exception as e:
                logger.warning(f"Error processing profile: {str(e)}")
                continue
        
        return processed_profiles
    
    def _process_transactions(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process and validate transactions"""
        processed_transactions = []
        
        for txn in transactions:
            try:
                processed = {
                    "transaction_id": self._clean_string(txn.get("transaction_id", "")),
                    "user_id": self._clean_string(txn.get("user_id", "")),
                    "transaction_date": self._parse_date(txn.get("transaction_date")),
                    "amount": self._parse_float(txn.get("amount")),
                    "currency": self._clean_string(txn.get("currency", "USD")),
                    "type": self._clean_string(txn.get("type")),
                    "description": self._clean_string(txn.get("description"))
                }
                
                processed_transactions.append(processed)
                
            except Exception as e:
                logger.warning(f"Error processing transaction: {str(e)}")
                continue
        
        return processed_transactions
    
    def _process_products(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process product catalog data"""
        # Template for product processing
        return products
    
    def _clean_string(self, value: Any) -> Optional[str]:
        """Clean and normalize string values"""
        if value is None:
            return None
        if isinstance(value, str):
            cleaned = value.strip()
            return cleaned if cleaned else None
        return str(value).strip() if value else None
    
    def _validate_email(self, email: Optional[str]) -> Optional[str]:
        """Validate email format"""
        if not email:
            return None
        
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(email_pattern, email):
            return email.lower()
        return None
    
    def _clean_phone(self, phone: Optional[str]) -> Optional[str]:
        """Clean and normalize phone numbers"""
        if not phone:
            return None
        
        # Remove non-digit characters except +
        cleaned = re.sub(r'[^\d+]', '', phone)
        return cleaned if cleaned else None
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[str]:
        """Parse and normalize date strings"""
        if not date_str:
            return None
        
        try:
            # Try common date formats
            formats = [
                "%Y-%m-%d",
                "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%dT%H:%M:%SZ",
                "%d/%m/%Y",
                "%m/%d/%Y"
            ]
            
            for fmt in formats:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    return dt.strftime("%Y-%m-%d")
                except:
                    continue
            
            return date_str
        except:
            return date_str
    
    def _parse_datetime(self, dt_str: Optional[str]) -> Optional[str]:
        """Parse and normalize datetime strings"""
        if not dt_str:
            return None
        
        try:
            # Try ISO format first
            if isinstance(dt_str, str):
                # Remove timezone info if present
                dt_str = dt_str.replace("Z", "").split("+")[0].split("-")[0]
                dt = datetime.fromisoformat(dt_str)
                return dt.isoformat()
        except:
            pass
        
        return dt_str
    
    def _parse_float(self, value: Any) -> Optional[float]:
        """Parse float values"""
        if value is None:
            return None
        
        if isinstance(value, (int, float)):
            return float(value)
        
        if isinstance(value, str):
            # Remove currency symbols and commas
            cleaned = value.replace("$", "").replace(",", "").replace(" ", "").strip()
            try:
                return float(cleaned)
            except:
                return None
        
        return None

