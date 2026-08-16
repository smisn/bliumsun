# app/services/borrow_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Dict
from datetime import datetime
from contextlib import asynccontextmanager

from app.repositories.borrow_repo import BorrowRepository
from app.repositories.device_repo import DeviceRepository
from app.models.borrow import BorrowRecord, BorrowStatus
from app.models.device import DeviceStatus
from app.schemas.borrow import BorrowApply, BorrowReturn
from app.core.redis_client import redis_client
from app.core.exceptions import BusinessException, ConflictException  # 修改这行


class BorrowService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.borrow_repo = BorrowRepository(db)
        self.device_repo = DeviceRepository(db)

    @asynccontextmanager
    async def acquire_lock(self, device_id: int, timeout: int = 10):
        """获取分布式锁"""
        lock_key = f"device:{device_id}:borrow"
        acquired = await redis_client.set_lock(lock_key, timeout)
        if not acquired:
            raise ConflictException("设备正在被其他用户申请借用")  # 使用 ConflictException
        try:
            yield
        finally:
            await redis_client.release_lock(lock_key)

    async def apply_borrow(self, user_id: int, apply_data: BorrowApply) -> BorrowRecord:
        """申请借用设备 - 带分布式锁"""
        async with self.acquire_lock(apply_data.device_id):
            # 检查设备状态
            device = await self.device_repo.get_by_id(apply_data.device_id)
            if not device:
                raise NotFoundException("设备不存在")  # 使用 NotFoundException

            if device.status not in [DeviceStatus.AVAILABLE]:
                raise BusinessException(400, f"设备当前状态为 {device.status.value}，不可借用")

            # 检查时间冲突
            conflict = await self.borrow_repo.check_time_conflict(
                apply_data.device_id, apply_data.expected_return_date
            )
            if conflict:
                raise ConflictException("设备在该时间段已被借用")

            # 创建借用记录
            borrow = await self.borrow_repo.create(
                device_id=apply_data.device_id,
                user_id=user_id,
                expected_return_date=apply_data.expected_return_date,
                purpose=apply_data.purpose,
                status=BorrowStatus.PENDING
            )

            # 更新设备状态为待审核
            await self.device_repo.update(apply_data.device_id, status=DeviceStatus.PENDING_BORROW)

            return borrow

    async def approve_borrow(self, borrow_id: int, admin_id: int, approved: bool, reject_reason: str = None):
        """审核借用申请"""
        borrow = await self.borrow_repo.get_by_id(borrow_id)
        if not borrow:
            raise NotFoundException("借用记录不存在")

        if borrow.status != BorrowStatus.PENDING:
            raise BusinessException(400, "该申请已处理")

        if approved:
            borrow = await self.borrow_repo.update(
                borrow_id,
                status=BorrowStatus.APPROVED,
                admin_id=admin_id,
                borrow_date=datetime.now()
            )
            # 更新设备状态
            await self.device_repo.update(borrow.device_id, status=DeviceStatus.BORROWED)
            # 增加借用计数
            device = await self.device_repo.get_by_id(borrow.device_id)
            await self.device_repo.update(
                borrow.device_id,
                total_borrow_count=(device.total_borrow_count or 0) + 1,
                hot_score=(device.hot_score or 0) + 1
            )
            # 清除缓存
            await redis_client.delete("hot_devices")
        else:
            borrow = await self.borrow_repo.update(
                borrow_id,
                status=BorrowStatus.REJECTED,
                admin_id=admin_id,
                reject_reason=reject_reason
            )
            # 恢复设备状态
            await self.device_repo.update(borrow.device_id, status=DeviceStatus.AVAILABLE)

        return borrow

    async def return_device(self, borrow_id: int, user_id: int, return_data: BorrowReturn):
        """归还设备"""
        borrow = await self.borrow_repo.get_by_id(borrow_id)
        if not borrow:
            raise NotFoundException("借用记录不存在")

        if borrow.user_id != user_id:
            raise ForbiddenException("只能归还自己借用的设备")

        if borrow.status not in [BorrowStatus.APPROVED, BorrowStatus.BORROWED]:
            raise BusinessException(400, "该记录无法归还")

        # 更新借用记录
        borrow = await self.borrow_repo.update(
            borrow_id,
            status=BorrowStatus.RETURN_PENDING,
            condition_on_return=return_data.condition,
            damage_description=return_data.damage_description,
            actual_return_date=datetime.now()
        )

        # 更新设备状态
        if return_data.condition == "damaged":
            # 损坏：生成维修工单
            await self.device_repo.update(borrow.device_id, status=DeviceStatus.DAMAGED)
        else:
            await self.device_repo.update(borrow.device_id, status=DeviceStatus.PENDING_RETURN)

        return borrow

    async def confirm_return(self, borrow_id: int, admin_id: int):
        """确认归还"""
        borrow = await self.borrow_repo.get_by_id(borrow_id)
        if not borrow:
            raise NotFoundException("借用记录不存在")

        if borrow.status != BorrowStatus.RETURN_PENDING:
            raise BusinessException(400, "该记录不是待确认归还状态")

        borrow = await self.borrow_repo.update(
            borrow_id,
            status=BorrowStatus.RETURNED,
            admin_id=admin_id
        )

        # 更新设备状态
        device = await self.device_repo.get_by_id(borrow.device_id)
        if device.status == DeviceStatus.PENDING_RETURN:
            await self.device_repo.update(borrow.device_id, status=DeviceStatus.AVAILABLE)

        return borrow