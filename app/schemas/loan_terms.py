# app/schemas/loan_terms.py

from typing import Optional
from pydantic import BaseModel


class LoanTermsBase(BaseModel):
    amortization_years: Optional[int] = None
    interest_rate: Optional[float] = None
    ltv_ratio: Optional[float] = None
    dscr: Optional[float] = None
    prepayment_penalty: Optional[str] = None
    notes: Optional[str] = None


class LoanTermsCreate(LoanTermsBase):
    pass


class LoanTermsUpdate(BaseModel):
    amortization_years: Optional[int] = None
    interest_rate: Optional[float] = None
    ltv_ratio: Optional[float] = None
    dscr: Optional[float] = None
    prepayment_penalty: Optional[str] = None
    notes: Optional[str] = None


class LoanTerms(LoanTermsBase):
    id: int
    loan_id: int

    class Config:
        orm_mode = True
