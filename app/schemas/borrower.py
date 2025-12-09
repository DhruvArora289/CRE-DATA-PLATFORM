# app/schemas/borrower.py

from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class BorrowerBase(BaseModel):
    name: str
    entity_type: Optional[str] = None  # LLC, LP, Corp, etc.


class BorrowerCreate(BorrowerBase):
    pass


class BorrowerUpdate(BaseModel):
    name: Optional[str] = None
    entity_type: Optional[str] = None


class Borrower(BorrowerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True
