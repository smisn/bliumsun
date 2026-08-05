"""
Pydantic Schema层（请求/响应数据验证）
"""
from app.schemas.common import PaginationParams, PaginatedResponse
from app.schemas.user import (
    UserBase,
    UserCreate,
    UserLogin,
    UserUpdate,
    UserResponse,
    TokenResponse,
)
from app.schemas.device import (
    DeviceBase,
    DeviceCreate,
    DeviceUpdate,
    DeviceResponse,
    DeviceSearchParams,
    DeviceImageBase,
    DeviceImageResponse,
)
from app.schemas.borrow import (
    BorrowApply,
    BorrowApprove,
    BorrowReturn,
    BorrowResponse,
)
from app.schemas.repair import (
    RepairTicketCreate,
    RepairTicketAssign,
    RepairTicketUpdate,
    RepairTicketResponse,
)

__all__ = [
    # Common
    "PaginationParams",
    "PaginatedResponse",
    # User
    "UserBase",
    "UserCreate",
    "UserLogin",
    "UserUpdate",
    "UserResponse",
    "TokenResponse",
    # Device
    "DeviceBase",
    "DeviceCreate",
    "DeviceUpdate",
    "DeviceResponse",
    "DeviceSearchParams",
    "DeviceImageBase",
    "DeviceImageResponse",
    # Borrow
    "BorrowApply",
    "BorrowApprove",
    "BorrowReturn",
    "BorrowResponse",
    # Repair
    "RepairTicketCreate",
    "RepairTicketAssign",
    "RepairTicketUpdate",
    "RepairTicketResponse",
]