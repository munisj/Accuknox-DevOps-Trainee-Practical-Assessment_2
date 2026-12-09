#!/usr/bin/env python3
"""
System Health Monitoring Script (Problem Statement 2 - Objective 1)
Monitors CPU usage, memory usage, disk space, and running process count.
Logs alerts to both console and a log file when thresholds are exceeded.
Uses only Python standard library modules for portability.
"""

import argparse
import logging
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime


def setup_logger(log_file: str) -> logging.Logger:
    logger = logging.getLogger("system_health")
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


def get_cpu_usage(sample_interval: float = 0.5) -> float:
    def read_proc_stat():
        with open("/proc/stat", "r", encoding="utf-8") as f:
            parts = f.readline().strip().split()[1:]
        values = [int(x) for x in parts]
        idle = values[3] + (values[4] if len(values) > 4 else 0)
        total = sum(values)
        return idle, total

    idle1, total1 = read_proc_stat()
    time.sleep(sample_interval)
    idle2, total2 = read_proc_stat()

    total_delta = total2 - total1
    idle_delta = idle2 - idle1
    if total_delta <= 0:
        return 0.0
    return round((1.0 - (idle_delta / total_delta)) * 100.0, 2)


def get_memory_usage() -> float:
    meminfo = {}
    with open("/proc/meminfo", "r", encoding="utf-8") as f:
        for line in f:
            key, value = line.split(":", 1)
            meminfo[key.strip()] = int(value.strip().split()[0])

    total = meminfo.get("MemTotal", 0)
    available = meminfo.get("MemAvailable", meminfo.get("MemFree", 0))
    if total <= 0:
        return 0.0
    used_pct = ((total - available) / total) * 100.0
    return round(used_pct, 2)


def get_disk_usage(path: str = "/") -> float:
    usage = shutil.disk_usage(path)
    return round((usage.used / usage.total) * 100.0, 2)


def get_process_count() -> int:
    try:
        pids = [name for name in os.listdir("/proc") if name.isdigit()]
        return len(pids)
    except OSError:
        out = subprocess.check_output(["ps", "-e", "--no-headers"], text=True)
        return len(out.strip().splitlines())


def main() -> int:
    parser = argparse.ArgumentParser(description="Linux System Health Monitor")
    parser.add_argument("--cpu-threshold", type=float, default=80.0, help="CPU usage alert threshold (%%)")
    parser.add_argument("--mem-threshold", type=float, default=80.0, help="Memory usage alert threshold (%%)")
    parser.add_argument("--disk-threshold", type=float, default=80.0, help="Disk usage alert threshold (%%)")
    parser.add_argument("--proc-threshold", type=int, default=300, help="Running process count threshold")
    parser.add_argument("--disk-path", default="/", help="Filesystem path to check")
    parser.add_argument("--log-file", default="system_health.log", help="Path to log file")
    args = parser.parse_args()

    logger = setup_logger(args.log_file)

    cpu = get_cpu_usage()
    mem = get_memory_usage()
    disk = get_disk_usage(args.disk_path)
    procs = get_process_count()

    logger.info(
        f"Health Check ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}): "
        f"CPU={cpu}%, Memory={mem}%, Disk({args.disk_path})={disk}%, Processes={procs}"
    )

    alerts = []
    if cpu > args.cpu_threshold:
        alerts.append(f"HIGH CPU USAGE: {cpu}% > {args.cpu_threshold}%")
    if mem > args.mem_threshold:
        alerts.append(f"HIGH MEMORY USAGE: {mem}% > {args.mem_threshold}%")
    if disk > args.disk_threshold:
        alerts.append(f"HIGH DISK USAGE ({args.disk_path}): {disk}% > {args.disk_threshold}%")
    if procs > args.proc_threshold:
        alerts.append(f"HIGH PROCESS COUNT: {procs} > {args.proc_threshold}")

    for alert in alerts:
        logger.warning(f"ALERT: {alert}")

    if not alerts:
        logger.info("All system metrics are within normal thresholds.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
