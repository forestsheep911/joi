import os
import sys

# 注入 PYTHONPATH
sys.path.append(os.path.abspath("src"))

# 设置环境变量，确保 Django 能连上数据库
os.environ["KHOJ_DATABASE_URL"] = "postgresql://postgres:khoj@localhost:5432/khoj"
os.environ["DJANGO_SETTINGS_MODULE"] = "khoj.settings"

import django
from django.apps import apps

def perform_sync():
    # 初始化 Django 环境
    django.setup()
    
    from vibe_secretary.utils.config import settings
    
    # 动态获取模型类，避免导入路径错误
    ChatModel = apps.get_model('database', 'ChatModel')
    AIModelApi = apps.get_model('database', 'AIModelApi')
    ServerChatSettings = apps.get_model('database', 'ServerChatSettings')
    
    print(f"🔄 正在配置阿里百炼模型: {settings.bailian_model_name}...")
    
    # 1. 创建 API 接口配置
    api, _ = AIModelApi.objects.update_or_create(
        openai_base_url=settings.bailian_base_url,
        defaults={
            "openai_api_key": settings.bailian_api_key
        }
    )
    
    # 2. 创建模型并关联 API
    model, _ = ChatModel.objects.update_or_create(
        name=settings.bailian_model_name,
        defaults={
            "model_type": "openai",
            "ai_model_api": api,
            "friendly_name": "小秘大脑 (阿里百炼)",
            "price_tier": "free"
        }
    )
    
    # 3. 锁定全局默认模型
    ServerChatSettings.objects.update_or_create(
        id=1,
        defaults={
            "chat_default": model,
            "chat_advanced": model
        }
    )

    print(f"✅ 成功关联百炼模型到 Khoj。")

if __name__ == "__main__":
    try:
        perform_sync()
    except Exception as e:
        print(f"❌ 同步失败: {e}")
