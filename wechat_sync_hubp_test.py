import logging
import sys
from datetime import datetime

import requests


API_URL = "https://****/api"
LOG_FILE = "hubp_api_test.log"
BOUNDARY = "----WebKitFormBoundaryv91BC2YWuJGpwu6q"

ACCOUNT = "demo-1"
PASSWORD = "123456"
STEPS = "33201"


def setup_logging():
    log_format = "%(asctime)s - %(levelname)s - %(message)s"

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter(log_format))

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(log_format))

    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger


logger = setup_logging()


def build_multipart_body(fields):
    parts = []
    for name, value in fields.items():
        parts.append(f"--{BOUNDARY}\r\n")
        parts.append(f'Content-Disposition: form-data; name="{name}"\r\n')
        parts.append("\r\n")
        parts.append(f"{value}\r\n")
    parts.append(f"--{BOUNDARY}--\r\n")
    return "".join(parts).encode("utf-8")


def test_hubp_api():
    fields = {
        "account": ACCOUNT,
        "password": PASSWORD,
        "steps": STEPS,
    }
    body = build_multipart_body(fields)

    headers = {
        "Content-Type": f"multipart/form-data; boundary={BOUNDARY}",
        "Accept": "application/json, text/plain, */*",
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36"
        ),
        "Origin": "https://****",
        "Referer": "https://****/",
    }

    logger.info("=" * 60)
    logger.info("开始测试 HubP 步数接口")
    logger.info("请求地址: %s", API_URL)
    logger.info("账号: %s", ACCOUNT)
    logger.info("步数: %s", STEPS)
    logger.info("请求时间: %s", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    logger.info("=" * 60)

    try:
        response = requests.post(API_URL, data=body, headers=headers, timeout=20)
    except requests.RequestException as exc:
        logger.exception("请求异常: %s", exc)
        return False

    logger.info("HTTP 状态码: %s", response.status_code)
    logger.info("响应 Content-Type: %s", response.headers.get("content-type"))
    logger.info("响应内容: %s", response.text[:3000])

    if response.status_code == 200:
        logger.info("接口请求成功")
        return True

    logger.warning("接口请求失败，状态码: %s", response.status_code)
    return False


if __name__ == "__main__":
    test_hubp_api()
