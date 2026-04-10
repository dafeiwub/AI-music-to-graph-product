"""
日志配置模块
配置和管理应用的日志记录
"""
import os
import logging
import logging.handlers
from datetime import datetime
from pathlib import Path


def setup_logger(name: str, log_dir: str = "logs") -> logging.Logger:
    """
    设置日志记录器

    Args:
        name: 日志记录器名称
        log_dir: 日志文件目录

    Returns:
        配置好的日志记录器
    """
    # 创建日志目录
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)

    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # 避免重复添加处理器
    if logger.handlers:
        return logger

    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件处理器 - 按日期轮转
    log_file = log_path / f"{name}.log"
    file_handler = logging.handlers.TimedRotatingFileHandler(
        log_file,
        when='midnight',  # 每天午夜轮转
        interval=1,
        backupCount=30,   # 保留30天的日志
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # 错误日志文件 - 单独记录错误
    error_log_file = log_path / f"{name}_error.log"
    error_handler = logging.handlers.TimedRotatingFileHandler(
        error_log_file,
        when='midnight',
        interval=1,
        backupCount=30,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    logger.addHandler(error_handler)

    logger.info(f"Logger '{name}' initialized")
    return logger


def get_request_info(request) -> dict:
    """
    获取请求信息

    Args:
        request: FastAPI请求对象

    Returns:
        包含请求信息的字典
    """
    return {
        "method": request.method,
        "url": str(request.url),
        "client_host": request.client.host if request.client else "unknown",
        "user_agent": request.headers.get("user-agent", "unknown"),
        "content_length": request.headers.get("content-length"),
        "timestamp": datetime.now().isoformat()
    }


def log_api_call(logger: logging.Logger, endpoint: str, request_info: dict, response_status: int = None, error: Exception = None):
    """
    记录API调用信息

    Args:
        logger: 日志记录器
        endpoint: API端点
        request_info: 请求信息
        response_status: 响应状态码
        error: 错误信息
    """
    log_data = {
        "endpoint": endpoint,
        "request": request_info
    }

    if response_status:
        log_data["response_status"] = response_status

    if error:
        log_data["error"] = str(error)
        logger.error(f"API Error: {log_data}", exc_info=True)
    else:
        logger.info(f"API Call: {log_data}")


# 创建全局日志记录器
app_logger = setup_logger("app")
api_logger = setup_logger("api")
audio_logger = setup_logger("audio_processor")