import subprocess
import time
import os
import signal
import sys

# 环境变量配置
os.environ["KHOJ_DATABASE_URL"] = "postgresql://postgres:khoj@localhost:5432/khoj"
os.environ["DOCKER_HOST"] = "unix:///Users/bxu/.colima/default/docker.sock"

processes = []

def start_process(command, name):
    print(f"🚀 正在启动 {name}...")
    p = subprocess.Popen(command, shell=True)
    processes.append(p)
    return p

def signal_handler(sig, frame):
    print("\n🛑 正在关闭所有服务...")
    for p in processes:
        p.terminate()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

try:
    # 1. 确保数据库容器运行
    subprocess.run("docker start vibe-db", shell=True, capture_output=True)
    
    # 2. 启动 Khoj 引擎 (大脑)
    # 增加 --anonymous-mode 避免本地开发弹出登录框
    start_process("uv run khoj run --anonymous-mode", "Khoj Engine (42110)")
    
    # 3. 稍等片刻让引擎就绪
    time.sleep(10)
    
    # 4. 启动 Vibe Gateway (灵魂)
    start_process("uv run python src/vibe_secretary/main.py", "Vibe Gateway (8000)")

    # 5. 启动 Vibe UI (窗口)
    start_process("uv run streamlit run src/vibe_secretary/app_ui.py", "Vibe UI (8501)")

    print("\n✅ 所有服务已拉起！")
    print("👉 聊天界面：http://localhost:8501")
    print("👉 引擎管理：http://localhost:42110")
    print("💡 按 Ctrl+C 退出并关闭所有服务。")

    while True:
        time.sleep(1)
except Exception as e:
    print(f"❌ 启动失败: {e}")
    signal_handler(None, None)
