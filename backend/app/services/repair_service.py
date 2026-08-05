from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Dict

from app.repositories.repair_repo import RepairRepository
from app.repositories.borrow_repo import BorrowRepository
from app.repositories.device_repo import DeviceRepository
from app.models.repair import RepairTicket, RepairStatus
from app.models.device import DeviceStatus
from app.schemas.repair import RepairTicketCreate, RepairTicketUpdate
from app.core.redis_client import redis_client
from app.core.exceptions import BusinessException, NotFoundException, ForbiddenException


class RepairService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repair_repo = RepairRepository(db)
        self.borrow_repo = BorrowRepository(db)
        self.device_repo = DeviceRepository(db)

    async def create_ticket(self, ticket_data: RepairTicketCreate, admin_id: int) -> RepairTicket:
        """创建维修工单（管理员）"""
        # 验证设备是否存在
        device = await self.device_repo.get_by_id(ticket_data.device_id)
        if not device:
            raise ValueError("设备不存在")

        # 如果有关联的借用记录，验证其存在
        if ticket_data.borrow_record_id:
            borrow = await self.borrow_repo.get_by_id(ticket_data.borrow_record_id)
            if not borrow:
                raise ValueError("借用记录不存在")

        ticket = await self.repair_repo.create(
            device_id=ticket_data.device_id,
            borrow_record_id=ticket_data.borrow_record_id,
            created_by=admin_id,
            fault_description=ticket_data.fault_description,
            fault_images=ticket_data.fault_images,
            priority=ticket_data.priority,
            status=RepairStatus.PENDING
        )

        # 更新设备状态
        await self.device_repo.update(ticket_data.device_id, status=DeviceStatus.REPAIR_PENDING)
        await redis_client.delete("hot_devices")

        return ticket

    async def assign_repairer(self, ticket_id: int, repairer_id: int, admin_id: int) -> RepairTicket:
        """分配维修人员"""
        ticket = await self.repair_repo.get_by_id(ticket_id)
        if not ticket:
            raise ValueError("工单不存在")

        if ticket.status != RepairStatus.PENDING:
            raise ValueError("该工单已被处理")

        ticket = await self.repair_repo.update(
            ticket_id,
            repairer_id=repairer_id,
            status=RepairStatus.REPAIRING
        )

        # 更新设备状态
        await self.device_repo.update(ticket.device_id, status=DeviceStatus.REPAIRING)

        return ticket

    async def update_status(self, ticket_id: int, repairer_id: int, update_data: RepairTicketUpdate):
        """更新维修状态（维修人员）"""
        ticket = await self.repair_repo.get_by_id(ticket_id)
        if not ticket:
            raise ValueError("工单不存在")

        if ticket.repairer_id != repairer_id:
            raise ValueError("只能更新分配给自己的工单")

        update_dict = update_data.model_dump(exclude_none=True)

        # 如果状态变为已维修，记录完成时间
        if update_data.status == RepairStatus.REPAIRED:
            update_dict['completed_at'] = datetime.now()

        ticket = await self.repair_repo.update(ticket_id, **update_dict)

        # 更新设备状态
        if update_data.status == RepairStatus.REPAIRED:
            await self.device_repo.update(ticket.device_id, status=DeviceStatus.REPAIRED)
        elif update_data.status == RepairStatus.UNREPAIRABLE:
            await self.device_repo.update(ticket.device_id, status=DeviceStatus.SCRAPPED)

        return ticket

    async def confirm_repair(self, ticket_id: int, admin_id: int) -> RepairTicket:
        """确认维修完成（管理员）"""
        ticket = await self.repair_repo.get_by_id(ticket_id)
        if not ticket:
            raise ValueError("工单不存在")

        if ticket.status != RepairStatus.REPAIRED:
            raise ValueError("该工单尚未维修完成")

        # 设备恢复可用
        await self.device_repo.update(ticket.device_id, status=DeviceStatus.AVAILABLE)
        await redis_client.delete("hot_devices")

        return ticket