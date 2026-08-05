from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func

from app.core.database import get_db
from app.core.response import Result, PageResult
from app.core.dependencies import get_current_user
from app.models.comment import DeviceComment
from app.models.user import User
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class CommentCreate(BaseModel):
    device_id: int
    content: str
    rating: int = 5
    parent_id: Optional[int] = None
    is_anonymous: bool = False


class CommentResponse(BaseModel):
    id: int
    device_id: int
    user_id: int
    username: Optional[str]
    content: str
    rating: int
    parent_id: Optional[int]
    like_count: int
    is_anonymous: bool
    created_at: str


@router.post("")
async def create_comment(
        comment_data: CommentCreate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """创建评论"""
    comment = DeviceComment(
        device_id=comment_data.device_id,
        user_id=current_user.id,
        content=comment_data.content,
        rating=comment_data.rating,
        parent_id=comment_data.parent_id,
        is_anonymous=comment_data.is_anonymous
    )
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return Result.success(data=comment, msg="评论成功")


@router.get("/device/{device_id}")
async def get_device_comments(
        device_id: int,
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=50),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取设备评论列表"""
    stmt = select(DeviceComment).where(
        DeviceComment.device_id == device_id,
        DeviceComment.parent_id.is_(None)
    ).order_by(DeviceComment.created_at.desc())

    count_stmt = select(func.count()).select_from(DeviceComment).where(
        DeviceComment.device_id == device_id,
        DeviceComment.parent_id.is_(None)
    )

    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    comments = result.scalars().all()

    return Result.success(data=PageResult(
        items=comments,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    ))