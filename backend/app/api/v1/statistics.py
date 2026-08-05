from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.response import Result
from app.core.dependencies import require_admin
from app.models.device import Device, DeviceStatus
from app.models.borrow import BorrowRecord, BorrowStatus
from app.models.repair import RepairTicket, RepairStatus
from app.models.user import User, UserRole

router = APIRouter()


@router.get("/overview", dependencies=[Depends(require_admin)])
async def get_overview_statistics(db: AsyncSession = Depends(get_db)):
    """获取总览统计数据（管理员）"""

    # 设备统计
    device_total = await db.execute(select(func.count()).select_from(Device))
    device_total = device_total.scalar()

    device_available = await db.execute(
        select(func.count()).select_from(Device).where(Device.status == DeviceStatus.AVAILABLE)
    )
    device_available = device_available.scalar()

    device_borrowed = await db.execute(
        select(func.count()).select_from(Device).where(Device.status == DeviceStatus.BORROWED)
    )
    device_borrowed = device_borrowed.scalar()

    device_repairing = await db.execute(
        select(func.count()).select_from(Device).where(
            Device.status.in_([DeviceStatus.REPAIR_PENDING, DeviceStatus.REPAIRING])
        )
    )
    device_repairing = device_repairing.scalar()

    # 借用统计
    borrow_today = await db.execute(
        select(func.count()).select_from(BorrowRecord).where(
            BorrowRecord.created_at >= datetime.now().replace(hour=0, minute=0, second=0)
        )
    )
    borrow_today = borrow_today.scalar()

    borrow_pending = await db.execute(
        select(func.count()).select_from(BorrowRecord).where(BorrowRecord.status == BorrowStatus.PENDING)
    )
    borrow_pending = borrow_pending.scalar()

    # 维修统计
    repair_pending = await db.execute(
        select(func.count()).select_from(RepairTicket).where(RepairTicket.status == RepairStatus.PENDING)
    )
    repair_pending = repair_pending.scalar()

    repair_repairing = await db.execute(
        select(func.count()).select_from(RepairTicket).where(RepairTicket.status == RepairStatus.REPAIRING)
    )
    repair_repairing = repair_repairing.scalar()

    # 用户统计
    user_total = await db.execute(select(func.count()).select_from(User))
    user_total = user_total.scalar()

    return Result.success(data={
        "devices": {
            "total": device_total,
            "available": device_available,
            "borrowed": device_borrowed,
            "repairing": device_repairing
        },
        "borrows": {
            "today": borrow_today,
            "pending": borrow_pending
        },
        "repairs": {
            "pending": repair_pending,
            "repairing": repair_repairing
        },
        "users": {
            "total": user_total
        }
    })