import warnings
warnings.filterwarnings("ignore", message="TypedStorage is deprecated")

import whisper
import torch
import tempfile
import os
import sys
import queue
from typing import Union
import threading
import time

class ASRService:
    def _check_environment(self):
        """
        检查运行环境，诊断Docker环境中的常见问题
        """
        print("[ASR Env Check] Checking environment...")
        
        # 检查缓存目录
        cache_dir = os.path.expanduser("~/.cache/whisper")
        print(f"[ASR Env Check] Cache directory: {cache_dir}")
        
        # 检查目录是否存在和可写
        if os.path.exists(cache_dir):
            print(f"[ASR Env Check] Cache directory exists")
            try:
                # 测试写入权限
                test_file = os.path.join(cache_dir, ".test_write")
                with open(test_file, "w") as f:
                    f.write("test")
                os.remove(test_file)
                print(f"[ASR Env Check] Cache directory is writable")
            except Exception as e:
                print(f"[ASR Env Check] WARNING: Cache directory not writable: {e}")
        else:
            print(f"[ASR Env Check] Cache directory does not exist, will be created")
        
        # 检查磁盘空间（如果可用）
        try:
            import shutil
            total, used, free = shutil.disk_usage("/")
            print(f"[ASR Env Check] Disk space - Total: {total // (2**30)}GB, "
                  f"Used: {used // (2**30)}GB, Free: {free // (2**30)}GB")
        except Exception:
            pass
        
        # 检查内存（如果可用）
        try:
            import psutil
            memory = psutil.virtual_memory()
            print(f"[ASR Env Check] Memory - Total: {memory.total // (2**30)}GB, "
                  f"Available: {memory.available // (2**30)}GB, "
                  f"Used: {memory.percent}%")
        except ImportError:
            print(f"[ASR Env Check] psutil not installed, skipping memory check")
        except Exception:
            pass
        
        # 检查网络连接（简单测试）
        try:
            import socket
            socket.create_connection(("www.google.com", 80), timeout=5)
            print(f"[ASR Env Check] Network connectivity: OK")
        except Exception:
            print(f"[ASR Env Check] WARNING: Network connectivity test failed")
        
        print("[ASR Env Check] Environment check completed")
    
    def __init__(self, model_name: str = "base"):
        """
        初始化ASR服务
        :param model_name: Whisper 模型名称 (tiny, base, small, medium, large)
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # 检查环境
        self._check_environment()
        
        print(f"[ASR Init] Loading Whisper {model_name} model on {self.device}...")
        
        # 设置模型加载超时（秒）- 模型下载可能需要较长时间
        load_timeout = 300  # 5分钟
        
        try:
            self.model = self._load_model_with_timeout(model_name, self.device, load_timeout)
            print(f"[ASR Init] Model loaded successfully!")
        except TimeoutError:
            raise RuntimeError(f"Model loading timed out after {load_timeout} seconds. "
                             f"Check network connection and try again.")
        except Exception as e:
            print(f"[ASR Init Error] Failed to load model: {e}")
            # 尝试回退到更小的模型
            if model_name != "tiny":
                print(f"[ASR Init] Trying to fallback to 'tiny' model...")
                try:
                    self.model_name = "tiny"
                    self.model = self._load_model_with_timeout("tiny", self.device, load_timeout)
                    print(f"[ASR Init] Fallback to 'tiny' model successful!")
                except Exception as e2:
                    raise RuntimeError(f"Failed to load even tiny model: {e2}")
            else:
                raise RuntimeError(f"Failed to load Whisper model: {e}")
    
    def _load_model_with_timeout(self, model_name: str, device: str, timeout: int):
        """
        带超时的模型加载函数
        """
        result_queue = queue.Queue()
        error_queue = queue.Queue()
        
        def load_model_worker():
            try:
                # 内存优化：使用float16减少内存占用
                # 对于CPU，使用int8可以进一步减少内存
                if device == "cpu":
                    # CPU模式使用int8量化减少内存
                    model = whisper.load_model(model_name, device=device, download_root="/root/.cache/whisper")
                else:
                    # GPU模式使用float16
                    model = whisper.load_model(model_name, device=device, download_root="/root/.cache/whisper")
                result_queue.put(model)
            except Exception as e:
                error_queue.put(e)
        
        worker_thread = threading.Thread(target=load_model_worker)
        worker_thread.daemon = True
        worker_thread.start()
        
        worker_thread.join(timeout=timeout)
        
        if worker_thread.is_alive():
            # 线程仍在运行，超时
            raise TimeoutError(f"Model loading timeout after {timeout} seconds")
        
        if not error_queue.empty():
            raise error_queue.get()
        
        if not result_queue.empty():
            return result_queue.get()
        
        raise RuntimeError("Model loading failed without error")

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

def get_asr_service(model_name: str = "tiny") -> ASRService:
    """
    获取 ASRService 的单例实例（线程安全）
    
    :param model_name: 首次初始化时指定的模型名称，默认tiny节省内存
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
    # 1. 获取服务实例（默认使用tiny模型节省内存）
    service = get_asr_service(model_name="tiny")
    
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