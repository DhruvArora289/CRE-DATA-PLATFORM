# app/api/v1/loans.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from datetime import date

from app.db.session import get_db
from app.db import crud
from app.schemas.loan import (
    Loan,
    LoanCreate,
    LoanUpdate,
)

router = APIRouter(prefix="/loans", tags=["Loans"])


# ---------------------------------------------------------
# GET /loans
# Query params: lender_id, borrower_id, property_type, status, min_amount...
# ---------------------------------------------------------
@router.get("/", response_model=list[Loan])
def list_loans(
    skip: int = 0,
    limit: int = 50,
    sort_by: str = "maturity_date",
    sort_desc: bool = False,

    lender_id: int | None = None,
    borrower_id: int | None = None,
    property_type: str | None = None,
    status: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    maturity_before: date | None = None,
    maturity_after: date | None = None,

    db: Session = Depends(get_db),
):
    loans = crud.get_loans(
        db,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        sort_desc=sort_desc,
        lender_id=lender_id,
        borrower_id=borrower_id,
        property_type=property_type,
        status=status,
        min_amount=min_amount,
        max_amount=max_amount,
        maturity_before=maturity_before,
        maturity_after=maturity_after,
    )
    return loans


# ---------------------------------------------------------
# GET /loans/{id}
# ---------------------------------------------------------
@router.get("/{loan_id}", response_model=Loan)
def get_loan(loan_id: int, db: Session = Depends(get_db)):
    loan = crud.get_loan(db, loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    return loan


# ---------------------------------------------------------
# POST /loans
# Supports nested LoanTerms
# ---------------------------------------------------------
@router.post("/", response_model=Loan, status_code=201)
def create_loan(payload: LoanCreate, db: Session = Depends(get_db)):
    try:
        loan = crud.create_loan(db, payload)
        return loan
    except Exception as exc:
        raise HTTPException(400, f"Failed to create loan: {exc}")


# ---------------------------------------------------------
# PUT /loans/{id}
# ---------------------------------------------------------
@router.put("/{loan_id}", response_model=Loan)
def update_loan(
    loan_id: int,
    updates: LoanUpdate,
    db: Session = Depends(get_db),
):
    loan = crud.update_loan(db, loan_id, updates.dict(exclude_unset=True))
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    return loan


# ---------------------------------------------------------
# DELETE /loans/{id}
# ---------------------------------------------------------
@router.delete("/{loan_id}", status_code=204)
def delete_loan(loan_id: int, db: Session = Depends(get_db)):
    ok = crud.delete_loan(db, loan_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Loan not found")
    return None


# ---------------------------------------------------------
# GET /loans/maturing
# e.g. /loans/maturing?start=2025-01-01&end=2025-03-01
# ---------------------------------------------------------
@router.get("/maturing/range", response_model=list[Loan])
def get_maturing_loans(
    start: date,
    end: date,
    skip: int = 0,
    limit: int = 200,
    db: Session = Depends(get_db),
):
    return crud.find_loans_maturing_between(db, start, end, skip, limit)
