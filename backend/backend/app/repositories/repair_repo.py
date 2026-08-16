from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from typing import Optional, List, Dict
from app.models.repair import RepairTicket, RepairStatus
from app.repositories.base import BaseRepository


class RepairRepository(BaseRepository[RepairTicket]):
    def __init__(self, db: AsyncSession):
        super().__init__(RepairTicket, db)

    async def get_by_repairer(self, repairer_id: int, page: int = 1, page_size: int = 10) -> Dict:
        stmt = select(RepairTicket).where(RepairTicket.repairer_id == repairer_id)
        count_stmt = select(func.count()).select_from(RepairTicket).where(RepairTicket.repairer_id == repairer_id)

        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar()

        stmt = stmt.order_by(RepairTicket.created_at.desc())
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

    async def get_all_with_filters(self, status: str = None, device_id: int = None,
                                   page: int = 1, page_size: int = 10) -> Dict:
        stmt = select(RepairTicket)
        count_stmt = select(func.count()).select_from(RepairTicket)

        filters = []
        if status:
            filters.append(RepairTicket.status == status)
        if device_id:
            filters.append(RepairTicket.device_id == device_id)

        if filters:
            stmt = stmt.where(and_(*filters))
            count_stmt = count_stmt.where(and_(*filters))

        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar()

        stmt = stmt.order_by(RepairTicket.created_at.desc())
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