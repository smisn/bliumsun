"""
数据模型层
"""
from app.models.user import User, UserRole
from app.models.device import Device, DeviceStatus, DeviceImage
from app.models.borrow import BorrowRecord, BorrowStatus
from app.models.repair import RepairTicket, RepairStatus, RepairPriority
from app.models.comment import DeviceComment
from app.models.audit_log import AuditLog

# 所有模型列表（用于数据库迁移）
__all__ = [
    "User",
    "UserRole",
    "Device",
    "DeviceStatus",
    "DeviceImage",
    "BorrowRecord",
    "BorrowStatus",
    "RepairTicket",
    "RepairStatus",
    "RepairPriority",
    "DeviceComment",
    "AuditLog",
]

# 模型映射表（用于动态导入）
MODELS = {
    "User": User,
    "Device": Device,
    "DeviceImage": DeviceImage,
    "BorrowRecord": BorrowRecord,
    "RepairTicket": RepairTicket,
    "DeviceComment": DeviceComment,
    "AuditLog": AuditLog,
}