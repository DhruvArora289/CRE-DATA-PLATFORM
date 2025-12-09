from datetime import datetime
from typing import Dict, Any, Optional
from app.core.logging import get_logger

logger = get_logger("transform")


class Transformer:
    """
    Cleans, validates, and normalizes raw loan records from your JSON structure.
    """

    def transform(self, raw: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            # Map JSON fields to DB-friendly format
            amount = raw.get("loan_amount")
            status = raw.get("status") or raw.get("loan_status") or "ACTIVE"
            lender_name = raw.get("lender_name") or raw.get("lender_id")
            borrower_name = raw.get("borrower_name")
            property_type = raw.get("property_type")
            # Use city + state as address if no address provided
            address = raw.get("property_address") or f"{raw.get('property_city','')} {raw.get('property_state','')}".strip()

            orig_date = raw.get("origination_date")
            mat_date = raw.get("maturity_date")

            # Convert dates to datetime.date
            def parse_date(d):
                if not d:
                    return None
                try:
                    return datetime.strptime(d, "%Y-%m-%d").date()
                except Exception:
                    logger.warning(f"Invalid date format: {d}")
                    return None

            normalized = {
                "loan": {
                    "amount": amount,
                    "status": status.upper(),
                    "origination_date": parse_date(orig_date),
                    "maturity_date": parse_date(mat_date),
                },
                "lender": {"name": lender_name},
                "borrower": {"name": borrower_name},
                "property": {
                    "address": address,
                    "property_type": property_type.upper() if property_type else "MULTIFAMILY",
                },
            }
            return normalized
        except Exception as e:
            logger.warning("Failed to transform record", extra={"error": str(e), "record": raw})
            return None
