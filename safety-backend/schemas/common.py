from pydantic import BaseModel
from typing import Any, Optional, List
import time


class ApiResponse(BaseModel):
    """统一响应格式"""
    code: int = 200
    message: str = "success"
    data: Any = None
    timestamp: int = 0

    @classmethod
    def success(cls, data=None, message="success"):
        return cls(code=200, message=message, data=data, timestamp=int(time.time() * 1000))

    @classmethod
    def error(cls, code=500, message="操作失败"):
        return cls(code=code, message=message, data=None, timestamp=int(time.time() * 1000))


class PaginatedResponse(BaseModel):
    """分页响应"""
    code: int = 200
    message: str = "success"
    data: dict = {}
    timestamp: int = 0

    @classmethod
    def success(cls, items: List, total: int, page: int = 1, page_size: int = 20):
        return cls(
            code=200,
            message="success",
            data={
                "items": items,
                "total": total,
                "page": page,
                "page_size": page_size,
                "pages": (total + page_size - 1) // page_size if page_size > 0 else 0,
            },
            timestamp=int(time.time() * 1000),
        )


class PaginationParams(BaseModel):
    """分页参数"""
    page: int = 1
    page_size: int = 20
