import os
import time
import uuid
from typing import List, Optional, Dict
from openai import OpenAI
from app.services.asr_service import get_asr_service
from app.services.knowledge_service import KnowledgeBaseRetriever
from app.services.tts_service import get_tts_service

# 配置 DashScope 基础 URL
DASHSCOPE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

class ChatService:
    def __init__(self):
        # 1. 初始化 LLM 客户端
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            raise ValueError("环境变量 DASHSCOPE_API_KEY 未配置")
        
        self.client = OpenAI(
            api_key=api_key,
            base_url=DASHSCOPE_BASE_URL,
        )
        
        # 2. 初始化 ASR 服务 (单例)
        self.asr_service = get_asr_service()
        
        # 3. 初始化 TTS 服务 (单例)
        self.tts_service = get_tts_service()
        
        # 4. 初始化知识库检索器
        try:
            # 确保路径正确，建议放在项目根目录或指定数据目录
            self.retriever = KnowledgeBaseRetriever(db_path="./chroma_db_scenic")
        except Exception as e:
            print(f"Warning: Failed to initialize KnowledgeBaseRetriever: {e}")
            self.retriever = None

    def transcribe_audio(self, audio_bytes: bytes) -> str:
        """
        语音转文字
        """
        return self.asr_service.recognize(audio_bytes)

    def _build_prompt(self, query: str, context_results: List[Dict]) -> str:
        """
        构建包含背景知识的 Prompt
        """
        if not context_results:
            return query
            
        context_text = "\n".join([f"- {res['content']}" for res in context_results])
        
        prompt = f"""
        你是一个专业的景区智能导览助手。请根据以下提供的【背景知识】回答用户的问题。
        如果【背景知识】中没有相关信息，请利用你的通用知识礼貌回答，但不要编造事实。
        回答要简洁、亲切，适合语音播报。

        【背景知识】：
        {context_text}

        【用户问题】：
        {query}

        【你的回答】：
        """
        return prompt

    def chat_with_knowledge(self, message: str, user_interests: Optional[List[str]] = None) -> str:
        """
        带知识库检索的聊天逻辑
        """
        # 1. 检索相关知识
        context_results = []
        if self.retriever:
            try:
                context_results = self.retriever.search(query=message, top_k=3)
            except Exception as e:
                print(f"Knowledge retrieval error: {e}")

        # 2. 构建 Prompt
        final_prompt = self._build_prompt(message, context_results)

        # 3. 调用 LLM 生成回答
        try:
            completion = self.client.chat.completions.create(
                model="qwen-plus", 
                messages=[{"role": "user", "content": final_prompt}],
                temperature=0.7
            )
            answer = completion.choices[0].message.content
            return answer
        except Exception as e:
            print(f"LLM generation error: {e}")
            return "抱歉，我现在有点忙，请稍后再试。"

    def generate_speech(self, text: str, voice: str = "qwen-tts-vd-bailian-voice-20260428184758023-9f94") -> bytes:
        """
        文字转语音
        """
        return self.tts_service.synthesize(text, voice)

    def process_voice_chat(self, audio_bytes: bytes, user_interests: Optional[List[str]] = None) -> Dict:
        """
        处理完整的语音聊天流程：ASR -> LLM -> TTS
        返回包含文本回答和音频URL的字典
        """
        # 1. ASR
        print(f"[Chat Debug] Starting voice chat with {len(audio_bytes)} bytes of audio")
        text_query = self.transcribe_audio(audio_bytes)
        print(f"[Chat Debug] ASR result: '{text_query}'")
        if not text_query:
            raise ValueError("ASR failed or empty speech")
            
        # 2. LLM
        answer_text = self.chat_with_knowledge(text_query, user_interests)
        
        # 3. TTS
        audio_data = self.generate_speech(answer_text)
        
        # 4. 保存音频文件到 data/uploads 目录（与 main.py 中的 /audio 端点一致）
        temp_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "uploads")
        os.makedirs(temp_dir, exist_ok=True)
        filename = f"{uuid.uuid4()}.mp3"
        filepath = os.path.join(temp_dir, filename)
        
        with open(filepath, "wb") as f:
            f.write(audio_data)
            
        # 返回通过 /audio 端点访问的路径
        audio_url = f"/audio/{filename}"
        
        return {
            "text": answer_text,
            "audio_url": audio_url
        }

# 全局单例
_chat_service_instance = None

def get_chat_service() -> ChatService:
    global _chat_service_instance
    if _chat_service_instance is None:
        _chat_service_instance = ChatService()
    return _chat_service_instance