from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import Result, PageResult
from app.core.dependencies import get_current_user, require_admin, require_repairer
from app.schemas.repair import (
    RepairTicketCreate, RepairTicketAssign, RepairTicketUpdate, RepairTicketResponse
)
from app.services.repair_service import RepairService
from app.models.user import User

router = APIRouter()


@router.get("/my-tickets")
async def get_my_tickets(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_repairer)
):
    """获取分配给自己的工单（维修人员）"""
    service = RepairService(db)
    result = await service.repair_repo.get_by_repairer(current_user.id, page, page_size)
    return Result.success(data=PageResult(
        items=[RepairTicketResponse.model_validate(item) for item in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        pages=result["pages"]
    ))


@router.get("", dependencies=[Depends(require_admin)])
async def get_all_tickets(
    status: str = Query(None, description="状态过滤"),
    device_id: int = Query(None, description="设备ID过滤"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取所有维修工单（管理员）"""
    service = RepairService(db)
    result = await service.repair_repo.get_all_with_filters(status, device_id, page, page_size)
    return Result.success(data=PageResult(
        items=[RepairTicketResponse.model_validate(item) for item in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        pages=result["pages"]
    ))


@router.post("", dependencies=[Depends(require_admin)])
async def create_ticket(
    ticket_data: RepairTicketCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建维修工单（管理员）"""
    service = RepairService(db)
    try:
        ticket = await service.create_ticket(ticket_data, current_user.id)
        return Result.success(data=RepairTicketResponse.model_validate(ticket), msg="工单创建成功")
    except ValueError as e:
        return Result.error(code=400, msg=str(e))


@router.put("/{ticket_id}/assign", dependencies=[Depends(require_admin)])
async def assign_ticket(
    ticket_id: int,
    assign_data: RepairTicketAssign,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """分配维修人员（管理员）"""
    service = RepairService(db)
    try:
        ticket = await service.assign_repairer(ticket_id, assign_data.repairer_id, current_user.id)
        return Result.success(data=RepairTicketResponse.model_validate(ticket), msg="已分配维修人员")
    except ValueError as e:
        return Result.error(code=400, msg=str(e))


@router.put("/{ticket_id}/status")
async def update_repair_status(
    ticket_id: int,
    update_data: RepairTicketUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_repairer)
):
    """更新维修状态（维修人员）"""
    service = RepairService(db)
    try:
        ticket = await service.update_status(ticket_id, current_user.id, update_data)
        return Result.success(data=RepairTicketResponse.model_validate(ticket), msg="状态更新成功")
    except ValueError as e:
        return Result.error(code=400, msg=str(e))


@router.put("/{ticket_id}/confirm", dependencies=[Depends(require_admin)])
async def confirm_repair(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """确认维修完成（管理员）"""
    service = RepairService(db)
    try:
        ticket = await service.confirm_repair(ticket_id, current_user.id)
        return Result.success(data=RepairTicketResponse.model_validate(ticket), msg="维修已确认完成")
    except ValueError as e:
        return Result.error(code=400, msg=str(e))