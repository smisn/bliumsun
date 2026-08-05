from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit_log import AuditLog
from app.repositories.base import BaseRepository


class AuditLogRepository(BaseRepository[AuditLog]):
    def __init__(self, db: AsyncSession):
        super().__init__(AuditLog, db)

    async def create_log(
            self,
            user_id: int = None,
            action: str = None,
            target_type: str = None,
            target_id: int = None,
            old_value: dict = None,
            new_value: dict = None,
            ip_address: str = None,
            user_agent: str = None
    ) -> AuditLog:
        return await self.create(
            user_id=user_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            old_value=old_value,
            new_value=new_value,
            ip_address=ip_address,
            user_agent=user_agent
        )