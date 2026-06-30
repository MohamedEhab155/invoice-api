from pydantic import BaseModel
from typing import Optional
from datetime import date


# ── Invoice Header ────────────────────────────────────────────
class InvoiceHeader(BaseModel):
    invoice_num:           str
    invoice_amount:        float
    invoice_date:          date
    source:                str
    invoice_currency_code: str


# ── Invoice Line ──────────────────────────────────────────────
class InvoiceLine(BaseModel):
    line_number:              int
    line_type_lookup_code:    str          # ITEM | TAX | FREIGHT | MISCELLANEOUS
    amount:                   float
    accounting_date:          date
    description:              Optional[str]   = None
    dist_code_combination_id: Optional[int]   = None
    quantity_invoiced:        Optional[float] = None
    unit_price:               Optional[float] = None

#______UPDATE______________________________________________________________________________________________________
class InvoiceHeaderUpdate(BaseModel):
    invoice_num:           Optional[str]   = None
    invoice_amount:        Optional[float] = None
    invoice_date:          Optional[date]  = None
    source:                Optional[str]   = None
    invoice_currency_code: Optional[str]   = None
 
 
class InvoiceLineUpdate(BaseModel):
    line_number: int

    line_type_lookup_code: Optional[str] = None
    amount: Optional[float] = None
    accounting_date: Optional[date] = None
    description: Optional[str] = None
    quantity_invoiced: Optional[float] = None
    unit_price: Optional[float] = None
 
# ── Response wrappers ─────────────────────────────────────────
class InvoiceHeaderResponse(InvoiceHeader):
    invoice_uuid: str
 
 
class InvoiceLineResponse(InvoiceLine):
    invoice_uuid: str
 
 
class InvoiceDetailResponse(BaseModel):
    header: InvoiceHeaderResponse
    lines:  list[InvoiceLineResponse]