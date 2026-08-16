from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class BusinessException(Exception):
    """业务逻辑异常"""

    def __init__(self, code: int = 400, message: str = "业务处理失败", data: Optional[dict] = None):
        self.code = code
        self.message = message
        self.data = data
        super().__init__(message)


class NotFoundException(BusinessException):
    """资源不存在异常"""

    def __init__(self, message: str = "资源不存在"):
        super().__init__(code=404, message=message)


class UnauthorizedException(BusinessException):
    """未授权异常"""

    def __init__(self, message: str = "请先登录"):
        super().__init__(code=401, message=message)


class ForbiddenException(BusinessException):
    """权限不足异常"""

    def __init__(self, message: str = "权限不足"):
        super().__init__(code=403, message=message)


class ConflictException(BusinessException):
    """资源冲突异常"""

    def __init__(self, message: str = "资源冲突"):
        super().__init__(code=409, message=message)


def register_exception_handlers(app: FastAPI):
    """注册全局异常处理器"""

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"code": exc.status_code, "msg": exc.detail, "data": None}
        )

    @app.exception_handler(BusinessException)
    async def business_exception_handler(request: Request, exc: BusinessException):
        return JSONResponse(
            status_code=exc.code,
            content={"code": exc.code, "msg": exc.message, "data": exc.data}
        )

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        logger.error(f"数据库完整性错误: {exc}")
        return JSONResponse(
            status_code=409,
            content={"code": 409, "msg": "数据冲突，请检查是否重复提交", "data": None}
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
        logger.error(f"数据库错误: {exc}")
        return JSONResponse(
            status_code=500,
            content={"code": 500, "msg": "数据库服务异常", "data": None}
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger.error(f"未知错误: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"code": 500, "msg": "服务器内部错误", "data": None}
        )