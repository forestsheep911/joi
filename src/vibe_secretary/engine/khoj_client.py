import httpx
import logging
from vibe_secretary.utils.config import settings

logger = logging.getLogger(__name__)

class KhojClient:
    def __init__(self, base_url: str = settings.khoj_base_url, api_key: str = settings.khoj_api_key):
        self.base_url = base_url
        self.headers = {}
        if api_key:
            self.headers["Authorization"] = f"Bearer {api_key}"

    async def query(self, prompt: str):
        """
        调用 Khoj 的本地 API 进行语义搜索。
        """
        # 将人格和提问组合成单一查询
        full_query = f"{settings.secretary_identity} {settings.system_prompt} \n 用户提问: {prompt}"
        
        payload = {
            "q": full_query,
            "stream": False
        }
        
        async with httpx.AsyncClient() as client:
            try:
                # 兼容 Khoj 本地运行时的路径 /api/chat
                target_url = "http://localhost:42110/api/chat"
                
                response = await client.post(
                    target_url,
                    json=payload,
                    headers=self.headers,
                    timeout=120.0
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                logger.error(f"Failed to query Khoj: {e}")
                return {"error": "小秘现在有点忙，请稍后再试。", "details": str(e)}
