#!/usr/bin/env python3
"""
容器启动预热脚本
按顺序预加载各个服务，避免首次请求卡顿
"""
import os
import sys
import time
import requests
import threading
from queue import Queue

# 后端基础URL
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# 预热请求结果
warmup_results = Queue()

def warmup_request(name: str, url: str, timeout: None = None):
    """
    发送预热请求（无超时限制，等待模型加载完成）
    """
    start_time = time.time()
    try:
        print(f"[Warmup] Starting: {name}... (this may take a while)")
        # timeout=None 表示无超时限制，等待直到完成
        response = requests.get(url, timeout=timeout)
        elapsed = time.time() - start_time

        if response.status_code == 200:
            print(f"[Warmup] ✓ {name} ready in {elapsed:.1f}s")
            warmup_results.put((name, True, elapsed, None))
        else:
            print(f"[Warmup] ✗ {name} failed: HTTP {response.status_code}")
            warmup_results.put((name, False, elapsed, f"HTTP {response.status_code}"))
    except requests.exceptions.Timeout:
        elapsed = time.time() - start_time
        print(f"[Warmup] ✗ {name} timeout after {elapsed:.1f}s")
        warmup_results.put((name, False, elapsed, "Timeout"))
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"[Warmup] ✗ {name} error: {e}")
        warmup_results.put((name, False, elapsed, str(e)))

def wait_for_backend(max_wait: int = 60):
    """
    等待后端服务就绪
    """
    print(f"[Warmup] Waiting for backend at {BACKEND_URL}...")
    start_time = time.time()

    while time.time() - start_time < max_wait:
        try:
            response = requests.get(f"{BACKEND_URL}/", timeout=5)
            if response.status_code == 200:
                print(f"[Warmup] Backend is ready!")
                return True
        except Exception:
            pass
        time.sleep(2)

    print(f"[Warmup] Backend not ready after {max_wait}s")
    return False

def main():
    print("=" * 50)
    print("Starting service warmup...")
    print("=" * 50)

    # 1. 等待后端就绪
    if not wait_for_backend(max_wait=60):
        print("[Warmup] Failed: Backend not available")
        sys.exit(1)

    # 2. 定义预热任务（按顺序执行，避免同时加载多个大模型）
    warmup_tasks = [
        # 任务1: 健康检查（快速）
        {
            "name": "Health Check",
            "url": f"{BACKEND_URL}/health",
            "timeout": None
        },
        # 任务2: 静态文件（验证WebView资源可访问）
        {
            "name": "Static Files",
            "url": f"{BACKEND_URL}/static/live2d/player.html",
            "timeout": None
        },
        # 任务3: 触发ASR模型加载（首次请求会加载模型，无超时等待）
        {
            "name": "ASR Model Load",
            "url": f"{BACKEND_URL}/health",
            "timeout": None  # 无超时，等待模型加载完成
        },
    ]

    # 3. 按顺序执行预热任务
    print(f"\n[Warmup] Running {len(warmup_tasks)} warmup tasks...\n")

    success_count = 0
    fail_count = 0

    for i, task in enumerate(warmup_tasks, 1):
        print(f"[Warmup] [{i}/{len(warmup_tasks)}] {task['name']}")
        warmup_request(
            name=task["name"],
            url=task["url"],
            timeout=task["timeout"]
        )

        # 等待上一个任务完成再进行下一个
        # 这样可以避免多个模型同时加载导致内存不足

    # 4. 等待所有任务完成
    print("\n[Warmup] Waiting for all tasks to complete...")
    time.sleep(5)

    # 5. 输出结果汇总
    print("\n" + "=" * 50)
    print("Warmup Results:")
    print("=" * 50)

    results = []
    while not warmup_results.empty():
        results.append(warmup_results.get())

    for name, success, elapsed, error in results:
        status = "✓ SUCCESS" if success else "✗ FAILED"
        error_info = f" ({error})" if error else ""
        print(f"  {status}: {name} ({elapsed:.1f}s){error_info}")

        if success:
            success_count += 1
        else:
            fail_count += 1

    print("-" * 50)
    print(f"Total: {len(results)}, Success: {success_count}, Failed: {fail_count}")
    print("=" * 50)

    if fail_count > 0:
        print("\n[Warmup] Warning: Some services failed to warm up")
        # 不退出，因为服务可能仍然可用
    else:
        print("\n[Warmup] All services warmed up successfully!")

if __name__ == "__main__":
    main()