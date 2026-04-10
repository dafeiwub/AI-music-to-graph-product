"""
AI Music to Graph - Backend API
FastAPI主入口文件
"""
import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = str(Path(__file__).parent.parent)
sys.path.append(project_root)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.upload import router as upload_router
from app.utils.log_viewer import router as log_router

# 初始化日志记录器
from app.utils.logger import setup_logger
logger = setup_logger("main")

app = FastAPI(
    title="AI Music Transcriber API",
    description="将音频文件转换为五线谱的AI服务",
    version="1.0.0"
)

# 配置CORS - 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite/React开发服务器
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(upload_router, prefix="/api", tags=["upload"])
app.include_router(log_router, tags=["logs"])

logger.info("FastAPI app started")


@app.get("/")
async def root():
    """健康检查接口"""
    logger.info("Health check requested")
    return {"status": "ok", "message": "AI Music Transcriber API is running"}


@app.get("/health")
async def health_check():
    """健康检查接口"""
    logger.info("Health check endpoint called")
    return {"status": "healthy"}
