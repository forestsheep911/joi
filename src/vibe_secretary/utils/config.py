from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    khoj_base_url: str = "http://localhost:42110/v1"
    khoj_api_key: str = ""
    
    assistant_name: str = "小秘"
    secretary_identity: str = "你叫‘小秘’，是 forestsheep 的工作助理。"
    system_prompt: str = "你只能基于知识库中的信息回答。"
    
    sensitive_keywords: List[str] = ["薪资", "密码", "紧急"]

    # 阿里百炼 / DashScope 配置
    bailian_api_key: str = ""
    bailian_model_name: str = "qwen-plus"
    bailian_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
