from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum, Text, ForeignKey, DECIMAL, JSON
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class RepairStatus(str, enum.Enum):
    PENDING = "pending"
    REPAIRING = "repairing"
    REPAIRED = "repaired"
    UNREPAIRABLE = "unrepairable"


class RepairPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class RepairTicket(Base):
    __tablename__ = "repair_tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    borrow_record_id = Column(Integer, ForeignKey("borrow_records.id"))
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False, index=True)
    created_by = Column(Integer, ForeignKey("users.id"))
    repairer_id = Column(Integer, ForeignKey("users.id"), index=True)
    status = Column(SQLEnum(RepairStatus), default=RepairStatus.PENDING, index=True)
    priority = Column(SQLEnum(RepairPriority), default=RepairPriority.MEDIUM)
    fault_description = Column(Text)
    fault_images = Column(JSON)  # 损坏照片URL数组
    repair_notes = Column(Text)
    repair_result = Column(Text)
    before_images = Column(JSON)
    after_images = Column(JSON)
    estimated_cost = Column(DECIMAL(10, 2))
    actual_cost = Column(DECIMAL(10, 2))
    completed_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())