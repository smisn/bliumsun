from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Dict, List
from datetime import datetime

from app.repositories.device_repo import DeviceRepository
from app.models.device import Device, DeviceStatus
from app.schemas.device import DeviceCreate, DeviceUpdate
from app.core.redis_client import redis_client
from app.core.exceptions import BusinessException, NotFoundException, ConflictException


class DeviceService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.device_repo = DeviceRepository(db)

    async def create_device(self, device_data: DeviceCreate, user_id: int) -> Device:
        # 检查序列号是否存在
        if device_data.serial_number:
            existing = await self.device_repo.get_by_serial(device_data.serial_number)
            if existing:
                raise ValueError("设备序列号已存在")

        device = await self.device_repo.create(
            name=device_data.name,
            model=device_data.model,
            category=device_data.category,
            serial_number=device_data.serial_number,
            description=device_data.description,
            location=device_data.location,
            purchase_date=device_data.purchase_date,
            warranty_expiry=device_data.warranty_expiry,
            main_image_url=device_data.main_image_url,
            created_by=user_id
        )

        # 清除热门设备缓存
        await redis_client.delete("hot_devices")
        return device

    async def get_device_list(self, keyword: str = None, category: str = None,
                              status: str = None, page: int = 1, page_size: int = 10) -> Dict:
        return await self.device_repo.search(keyword, category, status, page, page_size)

    async def get_device_detail(self, device_id: int) -> Optional[Device]:
        return await self.device_repo.get_by_id(device_id)

    async def update_device(self, device_id: int, update_data: DeviceUpdate) -> Optional[Device]:
        device = await self.device_repo.update(device_id, **update_data.model_dump(exclude_none=True))
        if device:
            await redis_client.delete("hot_devices")
        return device

    async def delete_device(self, device_id: int) -> bool:
        # 软删除 - 改为下架状态
        device = await self.device_repo.update(device_id, status=DeviceStatus.OFFLINE)
        if device:
            await redis_client.delete("hot_devices")
            return True
        return False

    async def get_hot_devices(self, limit: int = 10) -> List[Device]:
        # 先尝试从缓存获取
        cached = await redis_client.get("hot_devices")
        if cached:
            return cached

        devices = await self.device_repo.get_hot_devices(limit)
        # 缓存5分钟
        await redis_client.setex("hot_devices", 300, devices)
        return devices

    async def record_search_keyword(self, keyword: str):
        """记录搜索关键词热度"""
        if keyword and len(keyword) >= 2:
            key = f"search_keywords:{datetime.now().strftime('%Y%m%d')}"
            await redis_client.zincrby(key, 1, keyword)
            await redis_client.client.expire(key, 86400 * 7)  # 保留7天

    async def get_hot_keywords(self, limit: int = 10) -> List[str]:
        key = f"search_keywords:{datetime.now().strftime('%Y%m%d')}"
        results = await redis_client.zrevrange(key, 0, limit - 1, withscores=False)
        return results