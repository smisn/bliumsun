from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import Result
from app.core.dependencies import get_current_user
from app.schemas.user import UserCreate, UserLogin, UserResponse, TokenResponse, UserUpdate
from app.services.auth_service import AuthService
from app.services.email_service import EmailService
from app.models.user import User

router = APIRouter()
email_service = EmailService()


@router.post("/register")
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """用户注册"""
    service = AuthService(db)
    try:
        user = await service.register(user_data)
        return Result.success(data=UserResponse.model_validate(user), msg="注册成功")
    except ValueError as e:
        return Result.error(code=400, msg=str(e))


@router.post("/login")
async def login(
        login_data: UserLogin,
        request: Request,
        db: AsyncSession = Depends(get_db)
):
    """用户登录"""
    service = AuthService(db)
    result = await service.login(login_data.username, login_data.password, request)
    if not result:
        return Result.error(code=401, msg="用户名或密码错误")

    return Result.success(
        data=TokenResponse(
            access_token=result["access_token"],
            user=UserResponse.model_validate(result["user"])
        ),
        msg="登录成功"
    )


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """用户登出"""
    return Result.success(msg="登出成功")


@router.post("/send-code")
async def send_code(email: str):
    """发送验证码"""
    success = await email_service.send_verification_code(email)
    if not success:
        return Result.error(code=500, msg="邮件发送失败，请检查邮箱地址")
    return Result.success(msg="验证码已发送")


@router.post("/reset-password")
async def reset_password(
        email: str,
        code: str,
        new_password: str,
        db: AsyncSession = Depends(get_db)
):
    """重置密码"""
    # 验证验证码
    if not await email_service.verify_code(email, code):
        return Result.error(code=400, msg="验证码错误或已过期")

    from app.core.security import get_password_hash
    service = AuthService(db)
    user = await service.user_repo.get_by_email(email)
    if not user:
        return Result.error(code=404, msg="用户不存在")

    await service.user_repo.update(user.id, password_hash=get_password_hash(new_password))
    return Result.success(msg="密码重置成功")


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return Result.success(data=UserResponse.model_validate(current_user))


@router.put("/me")
async def update_me(
        update_data: UserUpdate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """更新当前用户信息"""
    service = AuthService(db)
    user = await service.update_profile(current_user.id, update_data)
    if not user:
        return Result.error(code=404, msg="用户不存在")
    return Result.success(data=UserResponse.model_validate(user), msg="信息更新成功")