from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from datetime import datetime
from typing import Optional, List, Dict
from app.models.borrow import BorrowRecord, BorrowStatus
from app.models.device import DeviceStatus
from app.repositories.base import BaseRepository


class BorrowRepository(BaseRepository[BorrowRecord]):
    def __init__(self, db: AsyncSession):
        super().__init__(BorrowRecord, db)

    async def check_time_conflict(self, device_id: int, expected_return_date: datetime) -> bool:
        """检查设备在指定时间段是否已被借用"""
        result = await self.db.execute(
            select(func.count())
            .select_from(BorrowRecord)
            .where(
                BorrowRecord.device_id == device_id,
                BorrowRecord.status.in_([BorrowStatus.APPROVED, BorrowStatus.BORROWED]),
                BorrowRecord.expected_return_date > datetime.now(),
                BorrowRecord.expected_return_date <= expected_return_date
            )
        )
        return result.scalar() > 0

    async def get_by_user(self, user_id: int, page: int = 1, page_size: int = 10) -> Dict:
        stmt = select(BorrowRecord).where(BorrowRecord.user_id == user_id)
        count_stmt = select(func.count()).select_from(BorrowRecord).where(BorrowRecord.user_id == user_id)

        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar()

        stmt = stmt.order_by(BorrowRecord.created_at.desc())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size
        }

    async def get_all_with_filters(self, status: str = None, user_id: int = None,
                                   device_id: int = None, page: int = 1, page_size: int = 10) -> Dict:
        stmt = select(BorrowRecord)
        count_stmt = select(func.count()).select_from(BorrowRecord)

        filters = []
        if status:
            filters.append(BorrowRecord.status == status)
        if user_id:
            filters.append(BorrowRecord.user_id == user_id)
        if device_id:
            filters.append(BorrowRecord.device_id == device_id)

        if filters:
            stmt = stmt.where(and_(*filters))
            count_stmt = count_stmt.where(and_(*filters))

        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar()

        stmt = stmt.order_by(BorrowRecord.created_at.desc())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size
        }

    async def get_active_borrow_by_device(self, device_id: int) -> Optional[BorrowRecord]:
        """获取设备的当前活跃借用记录"""
        result = await self.db.execute(
            select(BorrowRecord)
            .where(
                BorrowRecord.device_id == device_id,
                BorrowRecord.status.in_([BorrowStatus.APPROVED, BorrowStatus.BORROWED, BorrowStatus.RETURN_PENDING])
            )
            .order_by(BorrowRecord.created_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()