# app/etl/load.py
from app.db import crud
from app.schemas.loan import LoanCreate

class Loader:
    def __init__(self, db):
        self.db = db

    def get_or_create_lender(self, name: str):
        if not name:
            return None
        from app.schemas.lender import LenderCreate
        from app.db import crud
        return crud.create_lender(self.db, LenderCreate(name=name))

    def get_or_create_borrower(self, name: str):
        if not name:
            return None
        from app.schemas.borrower import BorrowerCreate
        from app.db import crud
        return crud.create_borrower(self.db, BorrowerCreate(name=name))

    def get_or_create_property(self, data: dict):
        if not data or "address" not in data:
            return None
        from app.schemas.property import PropertyCreate
        from app.db import crud
        return crud.create_property(self.db, PropertyCreate(**data))


    def load_record(self, loan_payload: LoanCreate, lender_name: str = None, borrower_name: str = None, property_data: dict = None):
        try:
            lender = self.get_or_create_lender(lender_name)
            borrower = self.get_or_create_borrower(borrower_name)
            prop = self.get_or_create_property(property_data)

            loan_payload.lender_id = lender.id if lender else None
            loan_payload.borrower_id = borrower.id if borrower else None
            loan_payload.property_id = prop.id if prop else None

            from app.db import crud
            crud.create_loan(self.db, payload=loan_payload)

        except Exception as e:
            import logging
            logging.getLogger("loader").error("Failed to load record", exc_info=e)
