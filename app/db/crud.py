from typing import List, Optional, Tuple, Dict, Any
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from sqlalchemy.exc import NoResultFound
from app.core.logging import get_logger
from app.db import models
from app.schemas.loan import LoanCreate
from app.schemas.lender import LenderCreate
from app.schemas.borrower import BorrowerCreate
from app.schemas.property import PropertyCreate
from app.schemas.loan_terms import LoanTermsCreate

logger = get_logger("crud")

def get_lender(db: Session, lender_id: int) -> Optional[models.Lender]:
    return db.query(models.Lender).filter(models.Lender.id == lender_id).one_or_none()


def get_lenders(db: Session, skip: int = 0, limit: int = 50, region: Optional[str] = None) -> List[models.Lender]:
    q = db.query(models.Lender)
    if region:
        q = q.filter(models.Lender.region == region)
    return q.offset(skip).limit(limit).all()


def create_lender(db: Session, payload: LenderCreate) -> models.Lender:
    lender = models.Lender(**payload.model_dump())  # Pydantic v2
    db.add(lender)
    db.commit()
    db.refresh(lender)
    logger.info("Created lender", extra={"lender_id": lender.id, "lender_name": lender.name})
    return lender


def get_borrower(db: Session, borrower_id: int) -> Optional[models.Borrower]:
    return db.query(models.Borrower).filter(models.Borrower.id == borrower_id).one_or_none()


def create_borrower(db: Session, payload: BorrowerCreate) -> models.Borrower:
    borrower = models.Borrower(**payload.model_dump())
    db.add(borrower)
    db.commit()
    db.refresh(borrower)
    logger.info("Created borrower", extra={"borrower_id": borrower.id, "borrower_name": borrower.name})
    return borrower


def get_property(db: Session, property_id: int) -> Optional[models.Property]:
    return db.query(models.Property).filter(models.Property.id == property_id).one_or_none()


def create_property(db: Session, payload: PropertyCreate) -> models.Property:
    prop = models.Property(**payload.model_dump())
    db.add(prop)
    db.commit()
    db.refresh(prop)
    logger.info("Created property", extra={"property_id": prop.id, "property_address": prop.address})
    return prop


def _apply_loan_filters(q, *,
                        lender_id: Optional[int] = None,
                        borrower_id: Optional[int] = None,
                        status: Optional[str] = None,
                        property_type: Optional[str] = None,
                        min_amount: Optional[float] = None,
                        max_amount: Optional[float] = None,
                        maturity_before: Optional[date] = None,
                        maturity_after: Optional[date] = None):
    if lender_id:
        q = q.filter(models.Loan.lender_id == lender_id)
    if borrower_id:
        q = q.filter(models.Loan.borrower_id == borrower_id)
    if status:
        q = q.filter(models.Loan.status == status)
    if property_type:
        q = q.join(models.Property, models.Loan.property).filter(models.Property.property_type == property_type)
    if min_amount is not None:
        q = q.filter(models.Loan.amount >= min_amount)
    if max_amount is not None:
        q = q.filter(models.Loan.amount <= max_amount)
    if maturity_before:
        q = q.filter(models.Loan.maturity_date <= maturity_before)
    if maturity_after:
        q = q.filter(models.Loan.maturity_date >= maturity_after)
    return q


def get_loans(db: Session,
              skip: int = 0,
              limit: int = 50,
              sort_by: str = "maturity_date",
              sort_desc: bool = False,
              **filters) -> List[models.Loan]:
    """
    Retrieve loans with pagination and flexible filters.
    Supported filters: lender_id, borrower_id, status, property_type,
    min_amount, max_amount, maturity_before, maturity_after
    """
    q = db.query(models.Loan).distinct()
    q = _apply_loan_filters(q, **filters)

    # basic sort safety (only allow few fields)
    if sort_by not in ("maturity_date", "amount", "origination_date", "id"):
        sort_by = "maturity_date"
    sort_col = getattr(models.Loan, sort_by)
    if sort_desc:
        sort_col = sort_col.desc()
    q = q.order_by(sort_col)

    return q.offset(skip).limit(limit).all()


def count_loans(db: Session, **filters) -> int:
    q = db.query(models.Loan)
    q = _apply_loan_filters(q, **filters)
    return q.count()


def create_lender(db: Session, payload: LenderCreate) -> models.Lender:
    lender = models.Lender(**payload.model_dump())  # Pydantic v2
    db.add(lender)
    db.commit()
    db.refresh(lender)
    logger.info("Created lender", extra={"lender_id": lender.id, "lender_name": lender.name})
    return lender


def create_borrower(db: Session, payload: BorrowerCreate) -> models.Borrower:
    borrower = models.Borrower(**payload.model_dump())
    db.add(borrower)
    db.commit()
    db.refresh(borrower)
    logger.info("Created borrower", extra={"borrower_id": borrower.id, "borrower_name": borrower.name})
    return borrower


def create_property(db: Session, payload: PropertyCreate) -> models.Property:
    prop = models.Property(**payload.model_dump())
    db.add(prop)
    db.commit()
    db.refresh(prop)
    logger.info("Created property", extra={"property_id": prop.id, "property_address": prop.address})
    return prop


def create_loan(db: Session, payload: LoanCreate) -> models.Loan:
    loan_data = payload.model_dump(exclude={"terms"})
    loan = models.Loan(**loan_data)
    db.add(loan)
    db.flush()  

    terms_payload = getattr(payload, "terms", None)
    if terms_payload:
        try:
            terms_obj = models.LoanTerms(
                **terms_payload.model_dump(),  # Pydantic v2
                loan_id=loan.id,
            )
            db.add(terms_obj)
        except Exception as exc:
            logger.exception("Failed to create loan terms", extra={"error": str(exc)})
            db.rollback()
            raise

    db.commit()
    db.refresh(loan)
    logger.info("Created loan", extra={"loan_id": loan.id, "amount": loan.amount})
    return loan


def get_loan(db: Session, loan_id: int) -> Optional[models.Loan]:
    return db.query(models.Loan).filter(models.Loan.id == loan_id).one_or_none()


def update_loan(db: Session, loan_id: int, updates: Dict[str, Any]) -> Optional[models.Loan]:
    """
    Partial update of a loan. `updates` should contain only allowed fields.
    Does not update nested LoanTerms (call update_loan_terms for that).
    """
    loan = get_loan(db, loan_id)
    if not loan:
        return None

    # allowed fields to update on Loan
    allowed = {"amount", "status", "maturity_date", "origination_date", "lender_id", "borrower_id", "property_id"}
    for k, v in updates.items():
        if k in allowed:
            setattr(loan, k, v)
    try:
        db.add(loan)
        db.commit()
        db.refresh(loan)
        logger.info("Updated loan", extra={"loan_id": loan.id})
        return loan
    except Exception as exc:
        db.rollback()
        logger.exception("Failed to update loan", extra={"loan_id": loan_id, "error": str(exc)})
        raise


def delete_loan(db: Session, loan_id: int) -> bool:
    loan = get_loan(db, loan_id)
    if not loan:
        return False
    try:
        db.delete(loan)
        db.commit()
        logger.info("Deleted loan", extra={"loan_id": loan_id})
        return True
    except Exception as exc:
        db.rollback()
        logger.exception("Failed to delete loan", extra={"loan_id": loan_id, "error": str(exc)})
        raise


# -------------------------
# LOAN TERMS helpers
# -------------------------
def get_loan_terms(db: Session, loan_id: int) -> Optional[models.LoanTerms]:
    return db.query(models.LoanTerms).filter(models.LoanTerms.loan_id == loan_id).one_or_none()


def update_loan_terms(db: Session, loan_id: int, updates: Dict[str, Any]) -> Optional[models.LoanTerms]:
    terms = get_loan_terms(db, loan_id)
    if not terms:
        return None
    allowed = {"amortization_years", "interest_rate", "ltv_ratio", "dscr", "prepayment_penalty", "notes"}
    for k, v in updates.items():
        if k in allowed:
            setattr(terms, k, v)
    try:
        db.add(terms)
        db.commit()
        db.refresh(terms)
        logger.info("Updated loan terms", extra={"loan_id": loan_id})
        return terms
    except Exception as exc:
        db.rollback()
        logger.exception("Failed to update loan terms", extra={"loan_id": loan_id, "error": str(exc)})
        raise


# -------------------------
# Bulk / ETL helpers
# -------------------------
def bulk_insert_loans(db: Session, records: List[Dict[str, Any]], batch_size: int = 200) -> Tuple[int, int]:
    """
    Insert many loan dicts in batches. Each `record` is expected to include
    fields matching Loan model + optional 'terms' dict.
    Returns (inserted_count, failed_count).
    """
    inserted = 0
    failed = 0
    buffer = []
    try:
        for rec in records:
            try:
                loan_terms = rec.pop("terms", None)
                loan_obj = models.Loan(**rec)
                db.add(loan_obj)
                db.flush()  # obtain loan_obj.id for terms
                if loan_terms:
                    terms_obj = models.LoanTerms(**{**loan_terms, "loan_id": loan_obj.id})
                    db.add(terms_obj)
                inserted += 1
                if inserted % batch_size == 0:
                    db.commit()
            except Exception as inner_exc:
                db.rollback()
                failed += 1
                logger.exception("Failed to insert record in bulk", extra={"error": str(inner_exc), "record": rec})
        # final commit for remaining
        db.commit()
    except Exception as exc:
        db.rollback()
        logger.exception("Bulk insert terminated", extra={"error": str(exc)})
        raise
    return inserted, failed


# -------------------------
# Convenience search helpers
# -------------------------
def find_loans_maturing_between(db: Session, start: date, end: date, skip: int = 0, limit: int = 200) -> List[models.Loan]:
    q = db.query(models.Loan).filter(models.Loan.maturity_date >= start, models.Loan.maturity_date <= end)
    return q.order_by(models.Loan.maturity_date).offset(skip).limit(limit).all()


def search_lenders_by_name_or_region(db: Session, qtext: str, skip: int = 0, limit: int = 50) -> List[models.Lender]:
    q = db.query(models.Lender).filter(
        or_(
            models.Lender.name.ilike(f"%{qtext}%"),
            models.Lender.region.ilike(f"%{qtext}%")
        )
    )
    return q.offset(skip).limit(limit).all()
