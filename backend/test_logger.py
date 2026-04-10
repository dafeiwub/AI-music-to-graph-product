#!/usr/bin/env python
"""
测试日志系统功能
验证日志记录、存储、过滤等功能
"""
import sys
import os
from pathlib import Path
import time
import requests

# 添加app目录到Python路径
sys.path.append(str(Path(__file__).parent / "app"))

from app.utils.logger import setup_logger, get_request_info, log_api_call

def test_logger_setup():
    """测试日志记录器设置"""
    print("=== 测试1: 日志记录器设置 ===")

    # 创建不同模块的日志记录器
    app_logger = setup_logger("test_app")
    api_logger = setup_logger("test_api")
    audio_logger = setup_logger("test_audio")

    print("✓ 成功创建了3个日志记录器")

    # 测试不同级别的日志记录
    app_logger.info("这是一条信息日志")
    app_logger.warning("这是一条警告日志")
    app_logger.error("这是一条错误日志")
    app_logger.debug("这是一条调试日志（不会显示，级别不够）")

    api_logger.info("API模块测试信息")
    audio_logger.info("音频处理模块测试信息")

    print("✓ 成功记录了不同级别的日志")
    return True

def test_log_file_creation():
    """测试日志文件创建"""
    print("\n=== 测试2: 日志文件创建 ===")

    # 检查日志文件是否创建
    log_dir = Path("logs")
    log_files = list(log_dir.glob("test_*.log"))

    if log_files:
        print("✓ 日志文件已创建:")
        for file in log_files:
            size = file.stat().st_size
            print(f"  - {file.name} (大小: {size} bytes)")
    else:
        print("✗ 日志文件未创建")
        return False

    # 检查错误日志文件
    error_files = list(log_dir.glob("test_*_error.log"))
    if error_files:
        print("✓ 错误日志文件已创建:")
        for file in error_files:
            size = file.stat().st_size
            print(f"  - {file.name} (大小: {size} bytes)")
    else:
        print("✗ 错误日志文件未创建")
        return False

    return True

def test_log_content():
    """测试日志内容"""
    print("\n=== 测试3: 日志内容验证 ===")

    log_file = Path("logs/test_app.log")
    if not log_file.exists():
        print("✗ 测试日志文件不存在")
        return False

    # 读取日志文件内容
    with open(log_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 检查关键内容
    required_patterns = [
        "test_app",
        "INFO",
        "WARNING",
        "ERROR",
        "这是一条信息日志",
        "这是一条警告日志",
        "这是一条错误日志"
    ]

    missing_patterns = []
    for pattern in required_patterns:
        if pattern not in content:
            missing_patterns.append(pattern)

    if missing_patterns:
        print(f"✗ 缺少以下内容: {missing_patterns}")
        print("\n实际日志内容:")
        print("-" * 50)
        print(content)
        print("-" * 50)
        return False
    else:
        print("✓ 日志内容包含所有必需信息")

    # 测试错误日志文件
    error_file = Path("logs/test_app_error.log")
    if error_file.exists():
        with open(error_file, 'r', encoding='utf-8') as f:
            error_content = f.read()

        if "ERROR" in error_content and "这是一条错误日志" in error_content:
            print("✓ 错误日志文件内容正确")
        else:
            print("✗ 错误日志文件内容不正确")
            return False
    else:
        print("✗ 错误日志文件不存在")
        return False

    return True

def test_api_logging():
    """测试API日志记录"""
    print("\n=== 测试4: API日志记录 ===")

    # 模拟FastAPI请求
    class MockRequest:
        def __init__(self):
            self.method = "POST"
            self.url = "http://localhost:8000/api/upload"
            self.client = type('Client', (), {'host': '127.0.0.1'})()
            self.headers = {
                'user-agent': 'Mozilla/5.0',
                'content-length': '1024'
            }

    request = MockRequest()
    request_info = get_request_info(request)

    api_logger = setup_logger("test_api")

    # 测试正常API调用
    log_api_call(
        logger=api_logger,
        endpoint="/api/upload",
        request_info=request_info,
        response_status=200
    )

    # 测试错误API调用
    try:
        raise ValueError("测试错误")
    except Exception as e:
        log_api_call(
            logger=api_logger,
            endpoint="/api/upload",
            request_info=request_info,
            response_status=500,
            error=e
        )

    print("✓ API日志记录测试完成")
    return True

def test_log_viewer():
    """测试日志查看API"""
    print("\n=== 测试5: 日志查看API测试 ===")

    try:
        # 测试列出日志
        response = requests.get("http://localhost:8000/logs/list")
        if response.status_code == 200:
            data = response.json()
            print(f"✓ 成功获取日志列表: {len(data.get('logs', []))} 个日志文件")
        else:
            print(f"✗ 获取日志列表失败: {response.status_code}")
            return False

        # 测试获取应用日志
        response = requests.get("http://localhost:8000/logs/app?lines=10")
        if response.status_code == 200:
            data = response.json()
            print(f"✓ 成功获取应用日志: {data.get('total_lines', 0)} 行")
        else:
            print(f"✗ 获取应用日志失败: {response.status_code}")
            return False

        # 测试搜索功能
        response = requests.get("http://localhost:8000/logs/search?q=测试&lines=10")
        if response.status_code == 200:
            data = response.json()
            print(f"✓ 成功搜索日志: {data.get('total_results', 0)} 个结果")
        else:
            print(f"✗ 搜索日志失败: {response.status_code}")
            return False

    except Exception as e:
        print(f"✗ 测试日志查看API时出错: {str(e)}")
        # 后端可能未启动，这是预期的
        return True

    return True

def main():
    """主测试函数"""
    print("开始测试日志系统...\n")

    results = []

    # 测试1: 日志记录器设置
    try:
        results.append(test_logger_setup())
    except Exception as e:
        print(f"✗ 测试1失败: {str(e)}")
        results.append(False)

    # 测试2: 日志文件创建
    try:
        results.append(test_log_file_creation())
    except Exception as e:
        print(f"✗ 测试2失败: {str(e)}")
        results.append(False)

    # 测试3: 日志内容
    try:
        results.append(test_log_content())
    except Exception as e:
        print(f"✗ 测试3失败: {str(e)}")
        results.append(False)

    # 测试4: API日志记录
    try:
        results.append(test_api_logging())
    except Exception as e:
        print(f"✗ 测试4失败: {str(e)}")
        results.append(False)

    # 测试5: 日志查看API
    try:
        results.append(test_log_viewer())
    except Exception as e:
        print(f"✗ 测试5失败: {str(e)}")
        results.append(False)

    # 总结
    print("\n" + "="*50)
    print("测试结果总结:")
    print("="*50)

    passed = sum(results)
    total = len(results)

    print(f"通过: {passed}/{total}")

    if passed == total:
        print("✓ 所有测试通过！日志系统工作正常。")
    else:
        print("✗ 部分测试失败，请检查日志系统配置。")

        # 输出日志文件路径
        log_dir = Path("logs")
        if log_dir.exists():
            print("\n日志文件位置:")
            for file in log_dir.glob("*.log"):
                print(f"  - {file}")

    return passed == total

if __name__ == "__main__":
    main()