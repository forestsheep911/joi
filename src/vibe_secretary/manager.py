import subprocess
import time
import sys
import os

# 核心修复：确保 manager.py 自身能找到 src 下的模块
sys.path.append(os.path.abspath("src"))

# 配置环境变量
ENV = {
    **os.environ,
    "KHOJ_DATABASE_URL": "postgresql://postgres:khoj@localhost:5432/khoj",
    "DOCKER_HOST": "unix:///Users/bxu/.colima/default/docker.sock",
    "PYTHONPATH": os.path.abspath("src"),
    "DJANGO_ALLOW_ASYNC_UNSAFE": "true"
}

def sync_model_to_db():
    from vibe_secretary.utils.config import settings
    if not settings.bailian_api_key or "your_" in settings.bailian_api_key:
        print("⚠️ 提示：未在 .env 中发现百炼 API Key，跳过同步。")
        return

    print(f"🔄 正在尝试同步模型配置: {settings.bailian_model_name}...")
    
    # 将百炼 Key 包装成标准 Bearer 格式以防万一
    api_key = settings.bailian_api_key
    if not api_key.startswith("sk-"):
        print("❌ 错误：百炼 API Key 格式似乎不正确 (应以 sk- 开头)。")
    
    # 这里的 python 脚本会尝试在 10 秒内完成数据库操作
    cmd_inner = f"""
from database.models import ChatModel
try:
    ChatModel.objects.all().update(is_active=False)
    ChatModel.objects.update_or_create(
        name='{settings.bailian_model_name}',
        defaults={{
            'model_type': 'openai',
            'api_key': '{api_key}',
            'base_url': '{settings.bailian_base_url}',
            'is_active': True
        }}
    )
    print('✅ DONE')
except Exception as e:
    print(f'ERROR: {{e}}')
"""
    try:
        # 增加 15 秒超时限制，防止卡死
        result = subprocess.run(
            ["uv", "run", "khoj", "manage", "shell", "-c", cmd_inner],
            env=ENV, capture_output=True, text=True, timeout=20
        )
        if "✅ DONE" in result.stdout:
            print("✅ 模型配置已自动同步到 Khoj 数据库。")
        else:
            print(f"⚠️ 同步失败 (可能数据库未就绪): {result.stderr or result.stdout}")
    except subprocess.TimeoutExpired:
        print("⚠️ 同步请求超时，跳过同步阶段。")

def kill_port(port):
    subprocess.run(f"lsof -ti :{port} | xargs kill -9", shell=True, capture_output=True)

def start_service(cmd, name, log_file):
    f = open(log_file, "w")
    return subprocess.Popen(cmd, shell=True, env=ENV, stdout=f, stderr=f)

try:
    # 1. 彻底清理
    for p in [42110, 8000, 8501]: kill_port(p)
    
    # 2. 同步模型 (带超时保护)
    sync_model_to_db()
    
    # 3. 启动 Khoj
    print("🚀 正在拉起 Khoj Engine (大脑)...")
    khoj = start_service("uv run khoj run --anonymous-mode", "Khoj Engine", "logs_khoj.txt")
    time.sleep(15)
    
    # 4. 启动 Gateway
    print("🚀 正在拉起 Vibe Gateway (灵魂)...")
    gateway = start_service("uv run python -m vibe_secretary.main", "Gateway", "logs_gateway.txt")
    time.sleep(5)
    
    # 5. 启动 UI
    print("🚀 正在拉起 Streamlit UI (窗口)...")
    ui = start_service("uv run streamlit run src/vibe_secretary/app_ui.py --server.headless true", "Streamlit UI", "logs_ui.txt")
    
    print("\n✅ [小秘] 全系统就绪！")
    print("👉 访问：http://localhost:8501")
    
    while True:
        if khoj.poll() is not None: break
        time.sleep(2)
except KeyboardInterrupt:
    print("\n🛑 正在关闭所有服务...")
    if 'khoj' in locals(): khoj.terminate()
    if 'gateway' in locals(): gateway.terminate()
    if 'ui' in locals(): ui.terminate()
except Exception as e:
    print(f"❌ 启动致命失败: {e}")
