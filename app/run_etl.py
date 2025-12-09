import asyncio
from pathlib import Path
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.etl.ingest_stream import StreamIngestor
from app.etl.transform import Transformer
from app.etl.load import Loader
from app.schemas.loan import LoanCreate, LoanStatus
from app.schemas.lender import LenderCreate
from app.schemas.property import PropertyCreate

PROJECT_ROOT = Path(__file__).parent  # app/
LOANS_FILE = PROJECT_ROOT / "data" / "sample_loans.json"
LENDERS_FILE = PROJECT_ROOT / "data" / "sample_lenders.json"


async def run_etl():
    db: Session = SessionLocal()
    loader = Loader(db)
    ingestor = StreamIngestor()
    transformer = Transformer()

    try:
        async for raw_lender in ingestor.ingest_file(LENDERS_FILE):
            if "name" in raw_lender:
                lender_payload = LenderCreate(**raw_lender)
                loader.get_or_create_lender(lender_payload.name)
    except FileNotFoundError:
        print(f"No lenders file found at {LENDERS_FILE}, skipping.")

    async for raw_loan in ingestor.ingest_file(LOANS_FILE):
        normalized = transformer.transform(raw_loan)
        if normalized:
            loan_data = normalized.get("loan", {})
            lender_name = normalized.get("lender", {}).get("name")
            borrower_name = normalized.get("borrower", {}).get("name")
            property_data = normalized.get("property", {})

            status_str = loan_data.get("status")
            if status_str not in LoanStatus.__members__:
                status_str = LoanStatus.MATURED.value

            loan_payload = LoanCreate(
                amount=loan_data.get("amount"),
                status=status_str,
                origination_date=loan_data.get("origination_date"),
                maturity_date=loan_data.get("maturity_date"),
                lender_id=None,
                borrower_id=None,
                property_id=None,
                terms=None
            )

            loader.load_record(
                loan_payload,
                lender_name=lender_name,
                borrower_name=borrower_name,
                property_data=property_data
            )

    db.close()
    print("ETL completed!")


if __name__ == "__main__":
    asyncio.run(run_etl())
