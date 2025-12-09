# app/api/v1/lenders.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import crud
from app.schemas.lender import (
    Lender,
    LenderCreate,
    LenderUpdate,
)

router = APIRouter(prefix="/lenders", tags=["Lenders"])


# ---------------------------------------------------------
# GET /lenders
# ---------------------------------------------------------
@router.get("/", response_model=list[Lender])
def list_lenders(
    skip: int = 0,
    limit: int = 50,
    region: str | None = None,
    db: Session = Depends(get_db),
):
    lenders = crud.get_lenders(db, skip=skip, limit=limit, region=region)
    return lenders


# ---------------------------------------------------------
# GET /lenders/{id}
# ---------------------------------------------------------
@router.get("/{lender_id}", response_model=Lender)
def get_lender(lender_id: int, db: Session = Depends(get_db)):
    lender = crud.get_lender(db, lender_id)
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    return lender


# ---------------------------------------------------------
# POST /lenders
# ---------------------------------------------------------
@router.post("/", response_model=Lender, status_code=201)
def create_lender(payload: LenderCreate, db: Session = Depends(get_db)):
    return crud.create_lender(db, payload)


# ---------------------------------------------------------
# PUT /lenders/{id}
# ---------------------------------------------------------
@router.put("/{lender_id}", response_model=Lender)
def update_lender(
    lender_id: int, updates: LenderUpdate, db: Session = Depends(get_db)
):
    lender = crud.get_lender(db, lender_id)
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")

    for k, v in updates.dict(exclude_unset=True).items():
        setattr(lender, k, v)

    db.add(lender)
    db.commit()
    db.refresh(lender)
    return lender
