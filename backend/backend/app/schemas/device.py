from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from app.models.device import DeviceStatus


class DeviceImageBase(BaseModel):
    image_url: str
    is_main: bool = False
    sort_order: int = 0


class DeviceImageResponse(DeviceImageBase):
    id: int
    created_at: datetime


class DeviceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    model: Optional[str] = None
    category: Optional[str] = None
    serial_number: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None


class DeviceCreate(DeviceBase):
    main_image_url: Optional[str] = None
    images: List[DeviceImageBase] = []


class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    model: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    status: Optional[DeviceStatus] = None
    main_image_url: Optional[str] = None


class DeviceResponse(DeviceBase):
    id: int
    status: DeviceStatus
    main_image_url: Optional[str]
    total_borrow_count: int
    hot_score: int
    created_at: datetime
    updated_at: datetime
    images: List[DeviceImageResponse] = []

    class Config:
        from_attributes = True


class DeviceSearchParams(BaseModel):
    keyword: Optional[str] = None
    category: Optional[str] = None
    status: Optional[DeviceStatus] = None
    page: int = 1
    page_size: int = 10