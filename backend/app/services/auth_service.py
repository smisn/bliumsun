from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from typing import Optional
from fastapi import Request
from app.core.exceptions import BusinessException, ConflictException

from app.core.security import verify_password, get_password_hash, create_access_token
from app.repositories.user_repo import UserRepository
from app.repositories.audit_log_repo import AuditLogRepository
from app.schemas.user import UserCreate, UserUpdate
from app.models.user import User


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
        self.audit_repo = AuditLogRepository(db)

    async def register(self, user_data: UserCreate) -> User:
        # 检查用户名是否存在
        existing = await self.user_repo.get_by_username(user_data.username)
        if existing:
            raise ValueError("用户名已存在")

        # 检查邮箱是否存在
        existing_email = await self.user_repo.get_by_email(user_data.email)
        if existing_email:
            raise ValueError("邮箱已被注册")

        # 创建用户
        user = await self.user_repo.create(
            username=user_data.username,
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),
            full_name=user_data.full_name,
            role=user_data.role,
            department=user_data.department,
            student_id=user_data.student_id,
            phone=user_data.phone
        )

        # 记录审计日志
        await self.audit_repo.create(
            user_id=user.id,
            action="register",
            target_type="user",
            target_id=user.id,
            new_value={"username": user.username, "email": user.email}
        )

        return user

    async def login(self, username: str, password: str, request: Request = None) -> Optional[dict]:
        user = await self.user_repo.get_by_username(username)
        if not user:
            return None

        if not verify_password(password, user.password_hash):
            return None

        if not user.is_active:
            return None

        # 更新最后登录时间
        await self.user_repo.update(
            user.id,
            last_login=datetime.now()
        )

        # 记录登录日志
        await self.audit_repo.create(
            user_id=user.id,
            action="login",
            target_type="user",
            target_id=user.id,
            ip_address=request.client.host if request else None,
            user_agent=request.headers.get("user-agent") if request else None
        )

        # 生成token
        token = create_access_token({"sub": user.id})

        return {
            "access_token": token,
            "user": user
        }

    async def get_current_user(self, user_id: int) -> Optional[User]:
        return await self.user_repo.get_by_id(user_id)

    async def update_profile(self, user_id: int, update_data: UserUpdate) -> Optional[User]:
        return await self.user_repo.update(
            user_id,
            **update_data.model_dump(exclude_none=True)
        )