from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum, Text, Date, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class DeviceStatus(str, enum.Enum):
    AVAILABLE = "available"
    PENDING_BORROW = "pending_borrow"
    BORROWED = "borrowed"
    PENDING_RETURN = "pending_return"
    DAMAGED = "damaged"
    REPAIR_PENDING = "repair_pending"
    REPAIRING = "repairing"
    REPAIRED = "repaired"
    SCRAPPED = "scrapped"
    OFFLINE = "offline"


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    model = Column(String(100))
    category = Column(String(50), index=True)
    serial_number = Column(String(100), unique=True)
    status = Column(SQLEnum(DeviceStatus), default=DeviceStatus.AVAILABLE, index=True)
    description = Column(Text)
    location = Column(String(100))
    purchase_date = Column(Date)
    warranty_expiry = Column(Date)
    main_image_url = Column(String(500))
    total_borrow_count = Column(Integer, default=0)
    hot_score = Column(Integer, default=0)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # 关系
    images = relationship("DeviceImage", back_populates="device", cascade="all, delete-orphan")


class DeviceImage(Base):
    __tablename__ = "device_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    image_url = Column(String(500), nullable=False)
    is_main = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())

    device = relationship("Device", back_populates="images")