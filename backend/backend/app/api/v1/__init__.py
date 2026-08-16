"""
API v1 版本路由
"""
from app.api.v1 import auth, devices, borrows, repairs, comments, statistics

# 所有路由模块列表
routers = [
    auth.router,
    devices.router,
    borrows.router,
    repairs.router,
    comments.router,
    statistics.router,
]

__all__ = ["routers", "auth", "devices", "borrows", "repairs", "comments", "statistics"]