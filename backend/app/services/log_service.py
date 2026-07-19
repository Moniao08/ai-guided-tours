import os
import requests
import uuid
import time
from typing import Optional, List, Dict

class LogService:
    def __init__(self):
        self.java_api_url = os.getenv("JAVA_API_URL", "http://localhost:8081")

    def save_chat_log(self, user_id: str, session_id: str, query: str, answer: str,
                      sentiment: Optional[str] = None, rating: Optional[int] = None,
                      duration: Optional[float] = None) -> bool:
        """
        保存聊天记录到 Java 后端
        """
        try:
            url = f"{self.java_api_url}/api/chat-logs/save"

            data = {
                "userId": user_id,
                "sessionId": session_id,
                "query": query,
                "answer": answer,
                "sentiment": sentiment,
                "rating": rating,
                "duration": duration
            }

            response = requests.post(url, json=data, timeout=5)
            if response.status_code == 200:
                print(f"[Log] Chat log saved: user={user_id}, query={query[:20]}...")
                return True
            else:
                print(f"[Log] Failed to save chat log: {response.status_code}")
                return False
        except Exception as e:
            print(f"[Log] Error saving chat log: {e}")
            return False

    def generate_user_id(self) -> str:
        """
        生成随机用户ID
        """
        return f"user_{int(time.time() * 1000)}"

    def generate_session_id(self) -> str:
        """
        生成随机会话ID
        """
        return str(uuid.uuid4())

# 全局单例
_log_service_instance = None

def get_log_service() -> LogService:
    global _log_service_instance
    if _log_service_instance is None:
        _log_service_instance = LogService()
    return _log_service_instance