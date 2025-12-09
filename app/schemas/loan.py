from __future__ import annotations  # top of your file
from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel
from enum import Enum

from app.schemas.loan_terms import LoanTerms, LoanTermsCreate

class LoanStatus(str, Enum):
    ACTIVE = "ACTIVE"
    MATURED = "MATURED"
    REFINANCED = "REFINANCED"
    DELAYED = "DELAYED"
    DEFAULTED = "DEFAULTED"
    DELINQUENT = "DELINQUENT"

class LoanBase(BaseModel):
    amount: float
    status: LoanStatus
    origination_date: Optional[date] = None
    maturity_date: Optional[date] = None
    lender_id: Optional[int] = None
    borrower_id: Optional[int] = None
    property_id: Optional[int] = None

class LoanCreate(LoanBase):
    terms: Optional[LoanTermsCreate] = None

class LoanUpdate(BaseModel):
    amount: Optional[float] = None
    status: Optional[LoanStatus] = None
    origination_date: Optional[date] = None
    maturity_date: Optional[date] = None
    lender_id: Optional[int] = None
    borrower_id: Optional[int] = None
    property_id: Optional[int] = None

class Loan(LoanBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    lender: Optional["Lender"]
    borrower: Optional["Borrower"]
    property: Optional["Property"]
    terms: Optional["LoanTerms"]

    class Config:
        from_attributes = True  # v2 replacement for orm_mode

# At the end of the file
from app.schemas.lender import Lender
from app.schemas.borrower import Borrower
from app.schemas.property import Property
from app.schemas.loan_terms import LoanTerms

Loan.update_forward_refs()
