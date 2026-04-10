#!/usr/bin/env python
"""
测试导入
"""
import sys
from pathlib import Path

print("Testing imports...")

try:
    # 测试导入API
    from api.upload import router as upload_router
    print("✓ API import successful")
except Exception as e:
    print(f"✗ API import failed: {e}")

try:
    # 测试导入服务
    from app.services.audio_processor import process_audio_file
    print("✓ Audio processor import successful")
except Exception as e:
    print(f"✗ Audio processor import failed: {e}")

try:
    # 测试导入FastAPI
    from fastapi import FastAPI
    print("✓ FastAPI import successful")
except Exception as e:
    print(f"✗ FastAPI import failed: {e}")

print("Done.")