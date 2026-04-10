#!/usr/bin/env python
"""
AI Music to Graph - 后端启动脚本
"""
import sys
import os
from pathlib import Path

# 添加app目录到Python路径
sys.path.append(str(Path(__file__).parent / "app"))

# 导入必要的模块
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.upload import router as upload_router

# 创建FastAPI应用
app = FastAPI(
    title="AI Music Transcriber API",
    description="将音频文件转换为五线谱的AI服务",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(upload_router, prefix="/api", tags=["upload"])

# 健康检查端点
@app.get("/")
async def root():
    return {"status": "ok", "message": "AI Music Transcriber API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)