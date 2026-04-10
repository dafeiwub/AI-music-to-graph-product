"""
日志查看工具
提供API接口来查看和分析日志
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from pathlib import Path
import re
from datetime import datetime, timedelta
import json

router = APIRouter(prefix="/logs", tags=["logs"])


def read_log_file(log_path: str, lines: int = 100) -> List[str]:
    """
    读取日志文件的最后N行

    Args:
        log_path: 日志文件路径
        lines: 要读取的行数

    Returns:
        日志行列表
    """
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            # 读取所有行
            all_lines = f.readlines()
            # 返回最后N行
            return all_lines[-lines:] if all_lines else []
    except FileNotFoundError:
        return []
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取日志文件失败: {str(e)}")


def filter_logs_by_level(log_lines: List[str], level: str) -> List[str]:
    """
    按日志级别过滤日志

    Args:
        log_lines: 日志行列表
        level: 日志级别 (ERROR, INFO, WARNING)

    Returns:
        过滤后的日志行
    """
    if not level:
        return log_lines

    level_upper = level.upper()
    pattern = rf"\b{level_upper}\b"

    return [line for line in log_lines if re.search(pattern, line)]


def filter_logs_by_time(log_lines: List[str], hours: int) -> List[str]:
    """
    按时间过滤日志（最近N小时）

    Args:
        log_lines: 日志行列表
        hours: 小时数

    Returns:
        过滤后的日志行
    """
    if not log_lines:
        return []

    cutoff_time = datetime.now() - timedelta(hours=hours)
    filtered_lines = []

    for line in log_lines:
        try:
            # 解析日志时间戳 (格式: 2026-04-10 15:30:45)
            time_str = line.split(' - ')[0]
            log_time = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')

            if log_time >= cutoff_time:
                filtered_lines.append(line)
        except:
            # 如果解析失败，包含所有行
            filtered_lines.append(line)

    return filtered_lines


@router.get("/list")
async def list_logs():
    """
    列出所有可用的日志文件
    """
    log_dir = Path("logs")
    if not log_dir.exists():
        return {"logs": []}

    log_files = []
    for file in log_dir.glob("*.log"):
        stat = file.stat()
        log_files.append({
            "name": file.name,
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "path": str(file)
        })

    return {"logs": log_files}


@router.get("/app")
async def get_app_logs(
    lines: int = Query(100, description="要读取的行数"),
    level: Optional[str] = Query(None, description="日志级别过滤"),
    hours: Optional[int] = Query(None, description="最近N小时的日志")
):
    """
    获取应用日志
    """
    log_file = Path("logs/app.log")

    if not log_file.exists():
        raise HTTPException(status_code=404, detail="应用日志文件不存在")

    # 读取日志
    log_lines = read_log_file(str(log_file), lines)

    # 过滤日志
    if level:
        log_lines = filter_logs_by_level(log_lines, level)

    if hours:
        log_lines = filter_logs_by_time(log_lines, hours)

    return {
        "log_file": "app.log",
        "total_lines": len(log_lines),
        "logs": log_lines
    }


@router.get("/api")
async def get_api_logs(
    lines: int = Query(100, description="要读取的行数"),
    level: Optional[str] = Query(None, description="日志级别过滤"),
    hours: Optional[int] = Query(None, description="最近N小时的日志")
):
    """
    获取API日志
    """
    log_file = Path("logs/api.log")

    if not log_file.exists():
        raise HTTPException(status_code=404, detail="API日志文件不存在")

    # 读取日志
    log_lines = read_log_file(str(log_file), lines)

    # 过滤日志
    if level:
        log_lines = filter_logs_by_level(log_lines, level)

    if hours:
        log_lines = filter_logs_by_time(log_lines, hours)

    return {
        "log_file": "api.log",
        "total_lines": len(log_lines),
        "logs": log_lines
    }


@router.get("/audio-processor")
async def get_audio_processor_logs(
    lines: int = Query(100, description="要读取的行数"),
    level: Optional[str] = Query(None, description="日志级别过滤"),
    hours: Optional[int] = Query(None, description="最近N小时的日志")
):
    """
    获取音频处理器日志
    """
    log_file = Path("logs/audio_processor.log")

    if not log_file.exists():
        raise HTTPException(status_code=404, detail="音频处理器日志文件不存在")

    # 读取日志
    log_lines = read_log_file(str(log_file), lines)

    # 过滤日志
    if level:
        log_lines = filter_logs_by_level(log_lines, level)

    if hours:
        log_lines = filter_logs_by_time(log_lines, hours)

    return {
        "log_file": "audio_processor.log",
        "total_lines": len(log_lines),
        "logs": log_lines
    }


@router.get("/errors")
async def get_error_logs(
    lines: int = Query(100, description="要读取的行数"),
    hours: Optional[int] = Query(None, description="最近N小时的日志")
):
    """
    获取所有错误日志
    """
    error_logs = []

    # 查找所有错误日志文件
    log_dir = Path("logs")
    if log_dir.exists():
        for error_file in log_dir.glob("*_error.log"):
            log_lines = read_log_file(str(error_file), lines)

            if hours:
                log_lines = filter_logs_by_time(log_lines, hours)

            error_logs.extend(log_lines)

    return {
        "total_errors": len(error_logs),
        "errors": error_logs
    }


@router.get("/search")
async def search_logs(
    q: str = Query(..., description="搜索关键词"),
    lines: int = Query(100, description="要读取的行数"),
    log_type: str = Query("app", description="日志类型 (app, api, audio_processor)")
):
    """
    搜索日志
    """
    if log_type == "app":
        log_file = Path("logs/app.log")
    elif log_type == "api":
        log_file = Path("logs/api.log")
    elif log_type == "audio_processor":
        log_file = Path("logs/audio_processor.log")
    else:
        raise HTTPException(status_code=400, detail="无效的日志类型")

    if not log_file.exists():
        raise HTTPException(status_code=404, detail="日志文件不存在")

    # 读取日志
    log_lines = read_log_file(str(log_file), lines)

    # 搜索关键词
    search_results = []
    pattern = re.compile(q, re.IGNORECASE)

    for line in log_lines:
        if pattern.search(line):
            search_results.append(line)

    return {
        "search_term": q,
        "total_results": len(search_results),
        "results": search_results
    }