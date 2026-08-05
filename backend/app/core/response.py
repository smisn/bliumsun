from typing import Any, Optional, Generic, TypeVar
from pydantic import BaseModel

T = TypeVar('T')


class Result(BaseModel, Generic[T]):
    code: int
    msg: str
    data: Optional[T] = None

    @classmethod
    def success(cls, data: Any = None, msg: str = "success") -> "Result":
        return cls(code=200, msg=msg, data=data)

    @classmethod
    def error(cls, code: int = 400, msg: str = "error", data: Any = None) -> "Result":
        return cls(code=code, msg=msg, data=data)


class PageResult(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    pages: int