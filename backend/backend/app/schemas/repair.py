from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.repair import RepairStatus, RepairPriority


class RepairTicketCreate(BaseModel):
    borrow_record_id: Optional[int] = None
    device_id: int
    fault_description: str
    fault_images: List[str] = []
    priority: RepairPriority = RepairPriority.MEDIUM


class RepairTicketAssign(BaseModel):
    repairer_id: int


class RepairTicketUpdate(BaseModel):
    status: Optional[RepairStatus] = None
    repair_notes: Optional[str] = None
    repair_result: Optional[str] = None
    before_images: List[str] = []
    after_images: List[str] = []
    actual_cost: Optional[float] = None


class RepairTicketResponse(BaseModel):
    id: int
    device_id: int
    device_name: Optional[str] = None
    borrow_record_id: Optional[int]
    created_by: Optional[int]
    repairer_id: Optional[int]
    repairer_name: Optional[str] = None
    status: RepairStatus
    priority: RepairPriority
    fault_description: Optional[str]
    fault_images: List[str] = []
    repair_notes: Optional[str]
    repair_result: Optional[str]
    before_images: List[str] = []
    after_images: List[str] = []
    estimated_cost: Optional[float]
    actual_cost: Optional[float]
    completed_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True