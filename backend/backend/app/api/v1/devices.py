from fastapi import APIRouter, Depends, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_db
from app.core.response import Result, PageResult
from app.core.dependencies import get_current_user, require_admin
from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceResponse, DeviceSearchParams
from app.services.device_service import DeviceService
from app.services.minio_service import MinioService
from app.models.user import User

router = APIRouter()
minio_service = MinioService()


@router.get("")
async def get_devices(
        keyword: str = Query(None, description="关键词搜索"),
        category: str = Query(None, description="设备分类"),
        status: str = Query(None, description="设备状态"),
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取设备列表（分页/搜索/过滤）"""
    service = DeviceService(db)
    result = await service.get_device_list(keyword, category, status, page, page_size)

    # 记录搜索关键词
    if keyword:
        await service.record_search_keyword(keyword)

    return Result.success(data=PageResult(
        items=[DeviceResponse.model_validate(item) for item in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        pages=result["pages"]
    ))


@router.get("/hot")
async def get_hot_devices(
        limit: int = Query(10, ge=1, le=50),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取热门设备"""
    service = DeviceService(db)
    devices = await service.get_hot_devices(limit)
    return Result.success(data=[DeviceResponse.model_validate(d) for d in devices])


@router.get("/hot-keywords")
async def get_hot_keywords(
        limit: int = Query(10, ge=1, le=30),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取热门搜索词"""
    service = DeviceService(db)
    keywords = await service.get_hot_keywords(limit)
    return Result.success(data=keywords)


@router.get("/{device_id}")
async def get_device_detail(
        device_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取设备详情"""
    service = DeviceService(db)
    device = await service.get_device_detail(device_id)
    if not device:
        return Result.error(code=404, msg="设备不存在")
    return Result.success(data=DeviceResponse.model_validate(device))


@router.post("", dependencies=[Depends(require_admin)])
async def create_device(
        device_data: DeviceCreate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """新增设备（管理员）"""
    service = DeviceService(db)
    try:
        device = await service.create_device(device_data, current_user.id)
        return Result.success(data=DeviceResponse.model_validate(device), msg="设备创建成功")
    except ValueError as e:
        return Result.error(code=400, msg=str(e))


@router.put("/{device_id}", dependencies=[Depends(require_admin)])
async def update_device(
        device_id: int,
        update_data: DeviceUpdate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """编辑设备（管理员）"""
    service = DeviceService(db)
    device = await service.update_device(device_id, update_data)
    if not device:
        return Result.error(code=404, msg="设备不存在")
    return Result.success(data=DeviceResponse.model_validate(device), msg="设备更新成功")


@router.delete("/{device_id}", dependencies=[Depends(require_admin)])
async def delete_device(
        device_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """下架设备（管理员）"""
    service = DeviceService(db)
    success = await service.delete_device(device_id)
    if not success:
        return Result.error(code=404, msg="设备不存在")
    return Result.success(msg="设备已下架")


@router.post("/upload-image", dependencies=[Depends(require_admin)])
async def upload_device_image(
        file: UploadFile = File(...),
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """上传设备图片"""
    url = await minio_service.upload_file(file, "devices")
    return Result.success(data={"url": url}, msg="上传成功")