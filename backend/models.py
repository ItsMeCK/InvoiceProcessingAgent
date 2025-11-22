from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date

class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    total: float

class InvoiceData(BaseModel):
    invoice_id: str
    vendor_name: str
    po_number: Optional[str] = None
    invoice_date: Optional[str] = None
    total_amount: float
    line_items: List[LineItem]

class ValidationResult(BaseModel):
    is_valid: bool
    errors: List[str] = []
    confidence_score: float
