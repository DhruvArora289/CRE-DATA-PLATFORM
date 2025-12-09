# app/db/models.py

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Date,
    Enum,
    ForeignKey,
    Text,
    DateTime,
    func,
    Index,
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


# --------------------------------------------------------
# Enums
# --------------------------------------------------------

PROPERTY_TYPES = (
    "MULTIFAMILY",
    "RETAIL",
    "OFFICE",
    "INDUSTRIAL",
    "HOTEL",
    "LAND",
)

LOAN_STATUS = (
    "ACTIVE",
    "MATURED",
    "REFINANCED",
    "DELAYED",
    "DEFAULTED",
    "DELINQUENT"
)


# --------------------------------------------------------
# LENDER
# --------------------------------------------------------
class Lender(Base):
    __tablename__ = "lenders"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    region = Column(String(100), nullable=True)
    website = Column(String(255), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    loans = relationship("Loan", back_populates="lender")

    def __repr__(self):
        return f"<Lender id={self.id} name={self.name}>"


# --------------------------------------------------------
# BORROWER
# --------------------------------------------------------
class Borrower(Base):
    __tablename__ = "borrowers"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    entity_type = Column(String(100), nullable=True)  # LLC, LP, Corp, Individual

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    loans = relationship("Loan", back_populates="borrower")

    def __repr__(self):
        return f"<Borrower id={self.id} name={self.name}>"


# --------------------------------------------------------
# PROPERTY
# --------------------------------------------------------
class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True)
    address = Column(String(255), nullable=False)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    zip_code = Column(String(20), nullable=True)

    property_type = Column(
        Enum(*PROPERTY_TYPES, name="property_type_enum"),
        nullable=False,
    )

    square_feet = Column(Integer, nullable=True)
    year_built = Column(Integer, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    loans = relationship("Loan", back_populates="property")

    __table_args__ = (
        Index("idx_property_address", "address", "city", "state"),
    )

    def __repr__(self):
        return f"<Property id={self.id} address={self.address}>"


# --------------------------------------------------------
# LOAN TERMS
# --------------------------------------------------------
class LoanTerms(Base):
    __tablename__ = "loan_terms"

    id = Column(Integer, primary_key=True)
    loan_id = Column(Integer, ForeignKey("loans.id", ondelete="CASCADE"), unique=True)

    amortization_years = Column(Integer, nullable=True)
    interest_rate = Column(Float, nullable=True)
    ltv_ratio = Column(Float, nullable=True)
    dscr = Column(Float, nullable=True)
    prepayment_penalty = Column(String(255), nullable=True)

    notes = Column(Text, nullable=True)

    loan = relationship("Loan", back_populates="terms")

    def __repr__(self):
        return f"<LoanTerms loan_id={self.loan_id} interest_rate={self.interest_rate}>"


# --------------------------------------------------------
# LOAN
# --------------------------------------------------------
class Loan(Base):
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True)
    amount = Column(Float, nullable=False)
    status = Column(Enum(*LOAN_STATUS, name="loan_status_enum"), nullable=False)

    origination_date = Column(Date, nullable=True)
    maturity_date = Column(Date, nullable=True)

    lender_id = Column(Integer, ForeignKey("lenders.id", ondelete="SET NULL"))
    borrower_id = Column(Integer, ForeignKey("borrowers.id", ondelete="SET NULL"))
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="SET NULL"))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lender = relationship("Lender", back_populates="loans")
    borrower = relationship("Borrower", back_populates="loans")
    property = relationship("Property", back_populates="loans")

    terms = relationship(
        "LoanTerms",
        back_populates="loan",
        uselist=False,
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("idx_loan_maturity", "maturity_date"),
        Index("idx_loan_amount", "amount"),
        Index("idx_loan_status", "status"),
    )

    def __repr__(self):
        return f"<Loan id={self.id} amount={self.amount} status={self.status}>"
