from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import Result, PageResult
from app.core.dependencies import get_current_user, require_admin
from app.schemas.borrow import BorrowApply, BorrowApprove, BorrowReturn, BorrowResponse
from app.services.borrow_service import BorrowService
from app.services.repair_service import RepairService
from app.schemas.repair import RepairTicketCreate
from app.models.user import User

router = APIRouter()


@router.post("/apply")
async def apply_borrow(
        apply_data: BorrowApply,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """申请借用设备"""
    service = BorrowService(db)
    try:
        borrow = await service.apply_borrow(current_user.id, apply_data)
        return Result.success(data=BorrowResponse.model_validate(borrow), msg="申请已提交，请等待审核")
    except ValueError as e:
        return Result.error(code=400, msg=str(e))


@router.get("/my")
async def get_my_borrows(
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取我的借用记录"""
    service = BorrowService(db)
    result = await service.borrow_repo.get_by_user(current_user.id, page, page_size)
    return Result.success(data=PageResult(
        items=[BorrowResponse.model_validate(item) for item in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        pages=result["pages"]
    ))


@router.get("", dependencies=[Depends(require_admin)])
async def get_all_borrows(
        status: str = Query(None, description="状态过滤"),
        user_id: int = Query(None, description="用户ID过滤"),
        device_id: int = Query(None, description="设备ID过滤"),
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取所有借用记录（管理员）"""
    service = BorrowService(db)
    result = await service.borrow_repo.get_all_with_filters(status, user_id, device_id, page, page_size)
    return Result.success(data=PageResult(
        items=[BorrowResponse.model_validate(item) for item in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        pages=result["pages"]
    ))


@router.put("/{borrow_id}/approve", dependencies=[Depends(require_admin)])
async def approve_borrow(
        borrow_id: int,
        approve_data: BorrowApprove,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """审核借用申请（管理员）"""
    service = BorrowService(db)
    try:
        borrow = await service.approve_borrow(
            borrow_id, current_user.id, approve_data.approved, approve_data.reject_reason
        )
        msg = "审核通过" if approve_data.approved else "已驳回"
        return Result.success(data=BorrowResponse.model_validate(borrow), msg=msg)
    except ValueError as e:
        return Result.error(code=400, msg=str(e))


@router.put("/{borrow_id}/return")
async def return_device(
        borrow_id: int,
        return_data: BorrowReturn,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """归还设备"""
    service = BorrowService(db)
    try:
        borrow = await service.return_device(borrow_id, current_user.id, return_data)

        # 如果损坏，自动生成维修工单
        if return_data.condition == "damaged":
            repair_service = RepairService(db)
            ticket = await repair_service.create_ticket(
                RepairTicketCreate(
                    device_id=borrow.device_id,
                    borrow_record_id=borrow_id,
                    fault_description=return_data.damage_description or "归还时报告损坏",
                    fault_images=return_data.damage_images
                ),
                current_user.id
            )
            return Result.success(
                data={"borrow": BorrowResponse.model_validate(borrow), "repair_ticket_id": ticket.id},
                msg="设备已归还，已自动创建维修工单"
            )

        return Result.success(data=BorrowResponse.model_validate(borrow), msg="归还申请已提交")
    except ValueError as e:
        return Result.error(code=400, msg=str(e))


@router.put("/{borrow_id}/confirm-return", dependencies=[Depends(require_admin)])
async def confirm_return(
        borrow_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """确认归还（管理员）"""
    service = BorrowService(db)
    try:
        borrow = await service.confirm_return(borrow_id, current_user.id)
        return Result.success(data=BorrowResponse.model_validate(borrow), msg="已确认归还")
    except ValueError as e:
        return Result.error(code=400, msg=str(e))