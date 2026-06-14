import os
import dashscope
from dashscope.audio.tts_v2 import *
import tempfile
import uuid

class TTSService:
    def __init__(self):
        # 从环境变量获取 API Key，或者在这里硬编码（不推荐生产环境）
        self.api_key = os.getenv("DASHSCOPE_API_KEY")
        if not self.api_key:
            raise ValueError("DASHSCOPE_API_KEY environment variable is not set.")
        
        dashscope.api_key = self.api_key

    def synthesize(self, text: str, voice: str = "Cheqwen-tts-vd-bailian-voice-20260428184758023-9f94rry") -> bytes:
        """
        将文本转换为语音
        
        参数:
            text: 要合成的文本
            voice: 音色名称 (例如: longxiaochun, longwan, longcheng 等)
            
        返回:
            音频文件的二进制内容 (MP3格式)
        """
        try:
            # 使用 CosyVoice 模型 (支持更自然的情感合成)
            # 如果报错，可以尝试切换为 'sambert-zhichu-v1' 等旧版模型
            synthesizer = SpeechSynthesizer(
                model='qwen-tts-vd-bailian-voice-20260428184758023-9f94', 
                voice=voice
            )

            audio = synthesizer.call(text)
            
            if audio.get_audio_data() is not None:
                return audio.get_audio_data()
            else:
                raise Exception(f"TTS Failed: {audio.get_error_message()}")

        except Exception as e:
            raise RuntimeError(f"TTS synthesis failed: {str(e)}")

# 全局单例
tts_service = TTSService()