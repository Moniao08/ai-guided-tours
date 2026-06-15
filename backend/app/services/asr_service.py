import whisper
import torch
import tempfile
import os
from typing import Union
import threading

class ASRService:
    def __init__(self, model_name: str = "base"):
        """
        初始化ASR服务
        :param model_name: Whisper 模型名称 (tiny, base, small, medium, large)
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading Whisper {model_name} model on {self.device}...")
        try:
            # load_model 会自动下载模型到缓存目录 (~/.cache/whisper)
            self.model = whisper.load_model(model_name, device=self.device)
            print("ASR model loaded successfully!")
        except Exception as e:
            raise RuntimeError(f"Failed to load Whisper model: {e}")

    def recognize(self, audio_source: Union[str, bytes], language: str = "zh") -> str:
        """
        识别语音并返回文字
        
        :param audio_source: 可以是文件路径(str) 或 音频二进制内容(bytes)
        :param language: 识别语言代码，默认中文 "zh"
        :return: 识别的文字内容
        """
        temp_file_path = None
        try:
            # 如果传入的是二进制数据，需要保存为临时文件供 Whisper 处理
            if isinstance(audio_source, bytes):
                print(f"[ASR Debug] Received {len(audio_source)} bytes of audio data")
                if len(audio_source) < 100:
                    print(f"[ASR Warning] Audio data seems too small: {len(audio_source)} bytes")
                
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                    tmp_file.write(audio_source)
                    temp_file_path = tmp_file.name
                source_to_transcribe = temp_file_path
            else:
                # 假设是文件路径
                if not os.path.exists(audio_source):
                    raise FileNotFoundError(f"Audio file not found: {audio_source}")
                source_to_transcribe = audio_source

            # 执行识别
            print(f"[ASR Debug] Starting transcription with language={language}")
            result = self.model.transcribe(
                source_to_transcribe,
                language=language,
                fp16=self.device == "cuda"  # GPU启用半精度加速
            )
            
            text = result.get("text", "").strip()
            print(f"[ASR Debug] Transcription result: '{text}' (length: {len(text)})")
            return text

        except Exception as e:
            raise RuntimeError(f"ASR recognition failed: {str(e)}")
        finally:
            # 清理临时文件
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                except Exception:
                    pass

# --- 全局单例管理 ---
_asr_service_instance = None
_asr_lock = threading.Lock()

def get_asr_service(model_name: str = "base") -> ASRService:
    """
    获取 ASRService 的单例实例（线程安全）
    
    :param model_name: 首次初始化时指定的模型名称
    :return: ASRService 实例
    """
    global _asr_service_instance
    if _asr_service_instance is None:
        with _asr_lock:
            # 双重检查锁定
            if _asr_service_instance is None:
                _asr_service_instance = ASRService(model_name=model_name)
    return _asr_service_instance

# --- 测试代码 ---
if __name__ == "__main__":
    # 1. 获取服务实例
    service = get_asr_service(model_name="base")
    
    # 2. 测试识别 (请替换为一个真实的音频文件路径进行测试)
    test_audio_path = "test_audio.wav" 
    if os.path.exists(test_audio_path):
        try:
            text = service.recognize(test_audio_path)
            print(f"识别结果: {text}")
        except Exception as e:
            print(f"错误: {e}")
    else:
        print(f"测试文件 {test_audio_path} 不存在，请提供一个音频文件进行测试。")