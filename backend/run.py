#!/usr/bin/env python
"""
AI Music to Graph - 后端启动脚本
"""
import sys
import os
from pathlib import Path

# 添加app目录到Python路径
sys.path.append(str(Path(__file__).parent / "app"))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.upload import router as upload_router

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


@app.get("/")
async def root():
    """健康检查接口"""
    return {"status": "ok", "message": "AI Music Transcriber API is running"}


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "run:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )