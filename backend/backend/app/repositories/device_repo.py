from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from typing import Optional, List, Dict, Any
from app.models.device import Device, DeviceStatus
from app.repositories.base import BaseRepository


class DeviceRepository(BaseRepository[Device]):
    def __init__(self, db: AsyncSession):
        super().__init__(Device, db)

    async def get_by_serial(self, serial_number: str) -> Optional[Device]:
        result = await self.db.execute(
            select(Device).where(Device.serial_number == serial_number)
        )
        return result.scalar_one_or_none()

    async def search(self, keyword: str = None, category: str = None,
                     status: str = None, page: int = 1, page_size: int = 10) -> Dict:
        stmt = select(Device)
        count_stmt = select(func.count()).select_from(Device)

        filters = []
        if keyword:
            filters.append(
                or_(
                    Device.name.like(f"%{keyword}%"),
                    Device.model.like(f"%{keyword}%"),
                    Device.description.like(f"%{keyword}%")
                )
            )
        if category:
            filters.append(Device.category == category)
        if status:
            filters.append(Device.status == status)

        if filters:
            stmt = stmt.where(and_(*filters))
            count_stmt = count_stmt.where(and_(*filters))

        # 分页
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar()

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

    async def get_hot_devices(self, limit: int = 10) -> List[Device]:
        result = await self.db.execute(
            select(Device)
            .where(Device.status == DeviceStatus.AVAILABLE)
            .order_by(Device.hot_score.desc(), Device.total_borrow_count.desc())
            .limit(limit)
        )
        return result.scalars().all()