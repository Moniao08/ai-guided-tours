import os
import dashscope
import base64
import requests
from dashscope.audio.tts_v2 import SpeechSynthesizer # 或者使用 MultiModalConversation

class TTSService:
    def __init__(self):
        self.api_key = os.getenv("DASHSCOPE_API_KEY")
        if not self.api_key:
            raise ValueError("DASHSCOPE_API_KEY not set")
        dashscope.api_key = self.api_key

    def synthesize(self, text: str, voice: str = "Cheqwen-tts-vd-bailian-voice-20260428184758023-9f94rry") -> bytes:
        # 使用之前验证过的 MultiModalConversation 方式或 SDK 方式
        # 这里以官方推荐方式为例
        response = dashscope.MultiModalConversation.call(
            model="qwen3-tts-vd-2026-01-26",
            api_key=self.api_key,
            text=text,
            voice=voice
        )
        
        if response.status_code == 200:
            output = response.output
            if hasattr(output, 'audio') and isinstance(output.audio, str):
                b64_str = output.audio.split(',', 1)[1] if ',' in output.audio else output.audio
                return base64.b64decode(b64_str)
            elif hasattr(output, 'audio') and isinstance(output.audio, bytes):
                return output.audio
            elif hasattr(output, 'audio') and isinstance(output.audio, dict) and 'url' in output.audio:
                return requests.get(output.audio['url']).content
        raise Exception(f"TTS failed: {response.message}")

_tts_service_instance = None
def get_tts_service():
    global _tts_service_instance
    if _tts_service_instance is None:
        _tts_service_instance = TTSService()
    return _tts_service_instance