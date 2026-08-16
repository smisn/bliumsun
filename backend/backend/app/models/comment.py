from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.sql import func
from app.core.database import Base


class DeviceComment(Base):
    __tablename__ = "device_comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    borrow_record_id = Column(Integer, ForeignKey("borrow_records.id"))
    parent_id = Column(Integer, ForeignKey("device_comments.id", ondelete="CASCADE"))
    content = Column(Text, nullable=False)
    rating = Column(Integer, default=5)
    is_anonymous = Column(Boolean, default=False)
    like_count = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())