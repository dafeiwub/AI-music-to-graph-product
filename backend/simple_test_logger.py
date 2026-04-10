#!/usr/bin/env python
"""
简单测试日志系统功能
"""
import sys
import os
from pathlib import Path

# 添加app目录到Python路径
sys.path.append(str(Path(__file__).parent / "app"))

def test_logger():
    """测试日志功能"""
    try:
        # 导入日志模块
        from app.utils.logger import setup_logger, get_request_info, log_api_call
        print("✓ 成功导入日志模块")

        # 创建日志记录器
        logger = setup_logger("test_logger")
        print("✓ 成功创建日志记录器")

        # 记录不同级别的日志
        logger.info("这是一条信息日志")
        logger.warning("这是一条警告日志")
        logger.error("这是一条错误日志")
        print("✓ 成功记录不同级别的日志")

        # 检查日志文件是否创建
        log_dir = Path("logs")
        if log_dir.exists():
            log_files = list(log_dir.glob("test_*.log"))
            if log_files:
                print(f"✓ 日志文件已创建: {[f.name for f in log_files]}")

                # 显示日志内容
                for log_file in log_files:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        print(f"\n{log_file.name} 内容:")
                        print("-" * 40)
                        print(content)
                        print("-" * 40)
            else:
                print("✗ 日志文件未创建")
        else:
            print("✗ logs目录不存在")

        # 测试错误日志文件
        error_log_file = log_dir / "test_logger_error.log"
        if error_log_file.exists():
            print("✓ 错误日志文件已创建")
            with open(error_log_file, 'r', encoding='utf-8') as f:
                content = f.read()
                print(f"\n错误日志内容:")
                print("-" * 40)
                print(content)
                print("-" * 40)
        else:
            print("✗ 错误日志文件未创建")

        # 测试API日志记录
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

        log_api_call(
            logger=logger,
            endpoint="/api/upload",
            request_info=request_info,
            response_status=200
        )

        print("✓ API日志记录测试完成")

        return True

    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始测试日志系统...\n")
    success = test_logger()

    if success:
        print("\n✓ 日志系统测试完成！")
    else:
        print("\n✗ 日志系统测试失败！")