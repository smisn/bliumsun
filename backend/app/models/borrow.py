from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum, Text, ForeignKey, Date
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class BorrowStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    BORROWED = "borrowed"
    RETURN_PENDING = "return_pending"
    RETURNED = "returned"


class BorrowRecord(Base):
    __tablename__ = "borrow_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    admin_id = Column(Integer, ForeignKey("users.id"))
    status = Column(SQLEnum(BorrowStatus), default=BorrowStatus.PENDING, index=True)
    borrow_date = Column(DateTime)
    expected_return_date = Column(DateTime, nullable=False)
    actual_return_date = Column(DateTime)
    borrow_days = Column(Integer)
    purpose = Column(Text)
    reject_reason = Column(String(255))
    condition_on_borrow = Column(String(20), default="normal")
    condition_on_return = Column(String(20))
    damage_description = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())