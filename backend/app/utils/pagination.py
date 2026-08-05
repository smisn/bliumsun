"""
分页工具
"""
from typing import TypeVar, Generic, List, Optional
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

T = TypeVar("T")


class PaginationParams(BaseModel):
    """分页参数"""
    page: int = 1
    page_size: int = 10


class PaginatedResult(BaseModel, Generic[T]):
    """分页结果"""
    items: List[T]
    total: int
    page: int
    page_size: int
    pages: int


async def paginate(
        db: AsyncSession,
        stmt: Select,
        page: int = 1,
        page_size: int = 10,
        order_by: Optional[any] = None,
) -> PaginatedResult:
    """
    通用分页查询函数

    Args:
        db: 数据库会话
        stmt: SQLAlchemy查询语句
        page: 页码
        page_size: 每页数量
        order_by: 排序字段

    Returns:
        PaginatedResult: 分页结果
    """
    # 计算总数
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # 分页查询
    if order_by:
        stmt = stmt.order_by(order_by)
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    items = result.scalars().all()

    return PaginatedResult(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size if total > 0 else 0,
    )