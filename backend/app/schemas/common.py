from pydantic import BaseModel, Field
from typing import Optional, Any, List, TypeVar, Generic
from datetime import datetime

T = TypeVar('T')


class PaginationParams(BaseModel):
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(10, ge=1, le=100, description="每页数量")


class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    pages: int