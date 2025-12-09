# app/schemas/lender.py

from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class LenderBase(BaseModel):
    name: str
    region: Optional[str] = None
    website: Optional[str] = None


class LenderCreate(LenderBase):
    pass


class LenderUpdate(BaseModel):
    name: Optional[str] = None
    region: Optional[str] = None
    website: Optional[str] = None


class Lender(LenderBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True
