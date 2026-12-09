#!/usr/bin/env python3
"""
Application Health Checker (Problem Statement 2 - Objective 4)
Checks application availability by sending an HTTP/HTTPS request,
evaluating status codes, measuring latency, and reporting UP or DOWN.
"""

import argparse
import logging
import ssl
import sys
import time
import urllib.error
import urllib.request


def setup_logger(log_file: str) -> logging.Logger:
    logger = logging.getLogger("app_health")
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


def check_app(url: str, timeout: float, insecure: bool) -> tuple[str, int | None, float, str]:
    ctx = None
    if url.lower().startswith("https://") and insecure:
        ctx = ssl._create_unverified_context()

    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "Accuknox-HealthChecker/1.0"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            status_code = resp.getcode()
            if 200 <= status_code < 400:
                return "UP", status_code, elapsed_ms, "Healthy response"
            return "DOWN", status_code, elapsed_ms, f"Unexpected HTTP status {status_code}"
    except urllib.error.HTTPError as e:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return "DOWN", e.code, elapsed_ms, f"HTTP error: {e.reason}"
    except urllib.error.URLError as e:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return "DOWN", None, elapsed_ms, f"Connection failed: {e.reason}"
    except Exception as e:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return "DOWN", None, elapsed_ms, f"Error: {e}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Application HTTP/HTTPS Health Checker")
    parser.add_argument("url", help="Target application URL (e.g. https://wisecow.local)")
    parser.add_argument("--timeout", type=float, default=5.0, help="Request timeout in seconds")
    parser.add_argument("--insecure", action="store_true", help="Skip TLS certificate verification")
    parser.add_argument("--log-file", default="app_health.log", help="Path to log file")
    args = parser.parse_args()

    logger = setup_logger(args.log_file)
    status, code, latency_ms, detail = check_app(args.url, args.timeout, args.insecure)

    code_str = str(code) if code is not None else "N/A"
    msg = f"URL={args.url} | STATUS={status} | HTTP_CODE={code_str} | LATENCY={latency_ms}ms | DETAIL={detail}"

    if status == "UP":
        logger.info(msg)
        return 0
    else:
        logger.error(msg)
        return 1


if __name__ == "__main__":
    sys.exit(main())
