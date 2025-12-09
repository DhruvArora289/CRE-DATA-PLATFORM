# app/schemas/property.py

from typing import Optional
from datetime import datetime
from pydantic import BaseModel
from enum import Enum


class PropertyType(str, Enum):
    MULTIFAMILY = "MULTIFAMILY"
    RETAIL = "RETAIL"
    OFFICE = "OFFICE"
    INDUSTRIAL = "INDUSTRIAL"
    HOTEL = "HOTEL"
    LAND = "LAND"


class PropertyBase(BaseModel):
    address: str
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None

    property_type: PropertyType
    square_feet: Optional[int] = None
    year_built: Optional[int] = None


class PropertyCreate(PropertyBase):
    pass


class PropertyUpdate(BaseModel):
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    property_type: Optional[PropertyType] = None
    square_feet: Optional[int] = None
    year_built: Optional[int] = None


class Property(PropertyBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True
