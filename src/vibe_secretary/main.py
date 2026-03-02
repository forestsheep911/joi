from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from vibe_secretary.engine.khoj_client import KhojClient
from vibe_secretary.utils.config import settings
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title=f"{settings.assistant_name} Gateway")
khoj = KhojClient()

class ChatRequest(BaseModel):
    prompt: str

def audit_message(prompt: str) -> bool:
    """
    安全审计：检查是否包含敏感关键词。
    """
    for keyword in settings.sensitive_keywords:
        if keyword in prompt:
            logger.warning(f"SECURITY: Blocked message containing sensitive keyword: {keyword}")
            return False
    return True

@app.get("/")
async def root():
    return {"status": "online", "message": f"{settings.assistant_name} 正在待命。"}

@app.post("/chat")
async def chat(request: ChatRequest):
    """
    接收消息，经过安全审计后转发给 Khoj 引擎。
    """
    # 1. 物理安全过滤层
    if not audit_message(request.prompt):
        return {
            "answer": "抱歉，由于涉及敏感话题或权限受限，我无法回答该问题。请联系 forestsheep 本人。",
            "flagged": True
        }
    
    # 2. 调用 Khoj 获取结果
    logger.info(f"Querying: {request.prompt}")
    result = await khoj.query(request.prompt)
    
    # 3. 结果处理与 Mock 回退
    if "error" in result or "details" in result:
        logger.error(f"Khoj Error: {result}")
        # 这里是我们的 Mock 逻辑
        mock_response = {
            "response": f"【小秘代答】你好！我是 forestsheep 的小秘。虽然我的大脑引擎（Khoj）目前还在初始化，但我已经收到了你的信息：'{request.prompt}'。你可以先在 data/public 下放点文档，或者等我连上大模型！",
            "mock": True
        }
        return mock_response
        
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
