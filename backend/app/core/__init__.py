"""
核心模块：配置、数据库、安全、异常处理等
"""
from app.core.config import settings
from app.core.database import Base, engine, AsyncSessionLocal, get_db
from app.core.redis_client import redis_client
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
)
from app.core.response import Result, PageResult
from app.core.dependencies import get_current_user, require_roles, require_admin, require_repairer
from app.core.exceptions import (
    register_exception_handlers,
    BusinessException,
    NotFoundException,
    UnauthorizedException,
    ForbiddenException,
    ConflictException,
)

__all__ = [
    "settings",
    "Base",
    "engine",
    "AsyncSessionLocal",
    "get_db",
    "redis_client",
    "verify_password",
    "get_password_hash",
    "create_access_token",
    "decode_access_token",
    "Result",
    "PageResult",
    "get_current_user",
    "require_roles",
    "require_admin",
    "require_repairer",
    "register_exception_handlers",
    "BusinessException",
    "NotFoundException",
    "UnauthorizedException",
    "ForbiddenException",
    "ConflictException",
]