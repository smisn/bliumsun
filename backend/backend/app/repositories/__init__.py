"""
数据访问层（Repository模式）
"""
from app.repositories.base import BaseRepository
from app.repositories.user_repo import UserRepository
from app.repositories.device_repo import DeviceRepository
from app.repositories.borrow_repo import BorrowRepository
from app.repositories.repair_repo import RepairRepository

__all__ = [
    "BaseRepository",
    "UserRepository",
    "DeviceRepository",
    "BorrowRepository",
    "RepairRepository",
]