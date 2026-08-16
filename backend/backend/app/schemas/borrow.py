from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from app.models.borrow import BorrowStatus
from typing import Optional, List


class BorrowApply(BaseModel):
    device_id: int
    expected_return_date: datetime
    purpose: Optional[str] = None

    @validator('expected_return_date')
    def validate_return_date(cls, v):
        if v <= datetime.now():
            raise ValueError('归还日期必须在当前时间之后')
        return v


class BorrowApprove(BaseModel):
    approved: bool
    reject_reason: Optional[str] = None


class BorrowReturn(BaseModel):
    condition: str = Field(..., description="normal/damaged")
    damage_description: Optional[str] = None
    damage_images: List[str] = []


class BorrowResponse(BaseModel):
    id: int
    device_id: int
    device_name: Optional[str] = None
    user_id: int
    username: Optional[str] = None
    status: BorrowStatus
    borrow_date: Optional[datetime]
    expected_return_date: datetime
    actual_return_date: Optional[datetime]
    purpose: Optional[str]
    reject_reason: Optional[str]
    condition_on_borrow: Optional[str]
    condition_on_return: Optional[str]
    damage_description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True