# app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings
from app.core.database import engine, Base
from app.core.redis_client import redis_client
from app.core.exceptions import register_exception_handlers
from app.api.v1 import auth, devices, borrows, repairs, comments, statistics

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("正在启动应用...")
    await redis_client.init()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("数据库连接成功")
    yield
    await redis_client.close()
    await engine.dispose()
    logger.info("应用已关闭")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册异常处理器
register_exception_handlers(app)

# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(devices.router, prefix="/api/v1/devices", tags=["设备"])
app.include_router(borrows.router, prefix="/api/v1/borrows", tags=["借用"])
app.include_router(repairs.router, prefix="/api/v1/repairs", tags=["维修"])
app.include_router(comments.router, prefix="/api/v1/comments", tags=["评价"])
app.include_router(statistics.router, prefix="/api/v1/statistics", tags=["统计"])


@app.get("/")
async def root():
    return {"msg": "校园设备借用与维修管理系统 API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )