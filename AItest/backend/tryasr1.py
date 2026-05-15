import whisper
import torch
import tempfile
import os
from typing import Union, List, Dict
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import StreamingResponse, JSONResponse
import uvicorn
import io
import traceback
import dashscope
import base64
import requests
import threading
import json

# 配置 DashScope API URL (北京地域)
dashscope.base_http_api_url = 'https://dashscope.aliyuncs.com/api/v1'

# --- Digital Human 服务类定义 (整合自 digital_human_service.py) ---
class DigitalHumanService:
    def __init__(self):
        """
        初始化 Live2D 数字人服务
        """
        self.base_url = "/static/live2d"
        self.model_name = "mark_free_zh"
        # 核心配置文件路径：指向 runtime 目录下的 .model3.json
        self.runtime_dir = "runtime"
        self.config_file_name = "mark_free_t04.model3.json"
        self.model_path = f"{self.base_url}/{self.model_name}/{self.runtime_dir}/{self.config_file_name}"
        
        # 缓存模型配置信息
        self._motion_groups = []
        self._expressions = []
        self._load_model_info()

    def _load_model_info(self):
        """
        尝试读取本地模型配置文件以获取动作和表情信息
        """
        # 注意：这里假设后端工作目录能访问到 static 文件夹，或者你需要使用绝对路径
        # 为了演示，我们暂时使用硬编码的默认值，如果文件存在则尝试解析
        local_config_path = os.path.join("static", "live2d", self.model_name, self.runtime_dir, self.config_file_name)
        try:
            if os.path.exists(local_config_path):
                with open(local_config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # 提取动作组
                motions = config.get("FileReferences", {}).get("Motions", {})
                self._motion_groups = list(motions.keys())
                
                # 提取表情 (如果有 Groups 定义)
                groups = config.get("Groups", [])
                for group in groups:
                    if group.get("Name") == "LipSync":
                        # LipSync 通常不是手动触发的表情，这里可以忽略或单独处理
                        pass
                    elif group.get("Target") == "Parameter":
                        # 这里可以根据需要提取更多参数信息
                        pass
                
                # 如果没有明确的 Expressions 文件引用，通常 Live2D Cubism 3 的表情是通过 Parameter 控制的
                # 这里暂时保留一些通用名称或从 Motion 中推断
                if not self._motion_groups:
                    self._motion_groups = ["Idle", "TapBody"]
                    
            else:
                print(f"Warning: Config file not found at {local_config_path}. Using defaults.")
                self._motion_groups = ["Idle", "Tap", "FlickDown", "FlickUp"] # 根据 mark_free_t04.model3.json 的内容
        except Exception as e:
            print(f"Error loading model info: {e}")
            self._motion_groups = ["Idle", "Tap", "FlickDown", "FlickUp"]

    def get_model_config(self):
        """
        获取模型配置信息
        """
        return {
            "model_path": self.model_path,
            "motions": self._motion_groups,
            "expressions": ["Neutral", "Happy", "Sad", "Angry"] # 示例表情，具体取决于模型实现
        }

    def generate_lip_sync(self, audio_path: str):
        """
        根据音频生成口型同步数据（Visemes）
        注：这里可以集成 Rhubarb Lip Sync 或简单音量分析
        """
        print(f"正在为音频分析口型: {audio_path}")
        # TODO: 集成真实的唇形同步算法
        # 暂时返回模拟数据
        return [
            {"time": 0.0, "value": 0},
            {"time": 0.5, "value": 0.8},
            {"time": 1.0, "value": 0}
        ]

# 全局单例变量 (Digital Human)
_digital_human_service_instance = None
_dh_lock = threading.Lock()

def get_digital_human_service():
    """
    获取 DigitalHumanService 的单例实例（线程安全）
    """
    global _digital_human_service_instance
    if _digital_human_service_instance is None:
        with _dh_lock:
            if _digital_human_service_instance is None:
                _digital_human_service_instance = DigitalHumanService()
    return _digital_human_service_instance

# --- TTS 服务类定义 (基于官方文档修复) ---
class TTSService:
    def __init__(self):
        # 从环境变量获取 API Key
        self.api_key = os.getenv("DASHSCOPE_API_KEY")
        if not self.api_key:
            print("Warning: DASHSCOPE_API_KEY not set. TTS will fail unless configured.")
            self.api_key = None
        
        if self.api_key:
            dashscope.api_key = self.api_key

    def synthesize(self, text: str, voice: str = "qwen-tts-vd-bailian-voice-20260428184758023-9f94") -> bytes:
        """
        将文本转换为语音
        
        参数:
            text: 要合成的文本
            voice: 音色名称 (例如: Cherry, longxiaochun, 等，取决于模型支持)
            
        返回:
            音频文件的二进制内容 (MP3格式)
        """
        if not self.api_key:
            raise RuntimeError("DashScope API Key is not configured.")

        try:
            # 使用官方推荐的 MultiModalConversation.call 方法
            response = dashscope.MultiModalConversation.call(
                model="qwen3-tts-vd-2026-01-26",
                api_key=self.api_key,
                text=text,
                voice=voice
            )
            
            # 检查请求是否成功
            if response.status_code == 200:
                output = response.output
                
                # 情况 1: audio 是 Base64 编码的字符串
                if hasattr(output, 'audio') and isinstance(output.audio, str):
                    try:
                        b64_str = output.audio
                        if ',' in b64_str:
                            b64_str = b64_str.split(',', 1)[1]
                        audio_bytes = base64.b64decode(b64_str)
                        return audio_bytes
                    except Exception as e:
                        raise Exception(f"Failed to decode Base64 audio: {str(e)}")
                
                # 情况 2: audio 是 bytes
                elif hasattr(output, 'audio') and isinstance(output.audio, bytes):
                    return output.audio
                
                # 情况 3: audio 是 URL (需要下载)
                elif hasattr(output, 'audio') and isinstance(output.audio, dict) and 'url' in output.audio:
                    audio_url = output.audio['url']
                    resp = requests.get(audio_url)
                    if resp.status_code == 200:
                        return resp.content
                    else:
                        raise Exception(f"Failed to download audio from URL: {resp.status_code}")
                
                else:
                    raise Exception(f"Unexpected audio format in response: {type(output.audio) if hasattr(output, 'audio') else 'No audio field'}")
                    
            else:
                error_msg = response.message if hasattr(response, 'message') else str(response)
                raise Exception(f"TTS API Error: {error_msg}")

        except Exception as e:
            traceback.print_exc()
            raise RuntimeError(f"TTS synthesis failed: {str(e)}")

# 初始化 TTS 服务单例
try:
    tts_service = TTSService()
except Exception as e:
    print(f"Warning: Failed to initialize TTS service: {e}")
    tts_service = None

# --- ASR 服务类定义 ---
class ASRService:
    def __init__(self, model_name: str = "base"):
        """
        初始化ASR服务
        """
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading Whisper {model_name} model on {self.device}...")
        try:
            self.model = whisper.load_model(model_name, device=self.device)
            print("ASR model loaded successfully!")
        except Exception as e:
            raise RuntimeError(f"Failed to load Whisper model: {e}")

    def recognize(self, audio_source: Union[str, bytes]) -> str:
        """
        识别语音并返回文字
        """
        temp_file_path = None
        try:
            if isinstance(audio_source, bytes):
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                    tmp_file.write(audio_source)
                    temp_file_path = tmp_file.name
                source_to_transcribe = temp_file_path
            else:
                if not os.path.exists(audio_source):
                    raise FileNotFoundError(f"Audio file not found: {audio_source}")
                source_to_transcribe = audio_source

            result = self.model.transcribe(
                source_to_transcribe,
                language="zh",
                fp16=self.device == "cuda"
            )
            
            return result.get("text", "").strip()

        except Exception as e:
            raise RuntimeError(f"ASR recognition failed: {str(e)}")
        finally:
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                except:
                    pass

# --- 全局单例初始化 (ASR) ---
try:
    asr_service = ASRService(model_name="base")
except Exception as e:
    print(f"Critical Error initializing ASR: {e}")
    asr_service = None

# --- FastAPI 应用定义 ---
app = FastAPI(
    title="Whisper ASR, TTS & Digital Human API",
    description="集成 ASR, TTS 和数字人服务的综合 API",
    version="1.0.0"
)

# --- Digital Human 接口 ---
@app.get("/digital-human/config")
def get_dh_config():
    """
    获取数字人模型配置
    """
    service = get_digital_human_service()
    return service.get_model_config()

@app.post("/digital-human/lip-sync")
async def generate_lip_sync_endpoint(file: UploadFile = File(...)):
    """
    上传音频文件，生成唇形同步数据
    """
    service = get_digital_human_service()
    
    # 保存上传文件为临时文件
    temp_file_path = None
    try:
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(contents)
            temp_file_path = tmp_file.name
        
        # 调用服务生成唇形数据
        visemes = service.generate_lip_sync(temp_file_path)
        
        return {
            "filename": file.filename,
            "visemes": visemes,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except:
                pass

# --- TTS 接口 ---
@app.post("/tts")
async def text_to_speech(
    text: str = Query(..., description="要合成的文本"),
    voice: str = Query("qwen-tts-vd-bailian-voice-20260428184758023-9f94", description="音色名称")
):
    """
    文本转语音接口
    """
    if not text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    if tts_service is None:
        raise HTTPException(status_code=500, detail="TTS Service not available or not initialized")

    try:
        print(f"Received TTS request: text='{text[:20]}...', voice='{voice}'")
        audio_bytes = tts_service.synthesize(text, voice)
        
        return StreamingResponse(
            io.BytesIO(audio_bytes),
            media_type="audio/mpeg",
            headers={"Content-Disposition": "attachment; filename=speech.mp3"}
        )
        
    except Exception as e:
        print(f"TTS Error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"TTS synthesis failed: {str(e)}")

# --- ASR 接口 ---
@app.get("/")
def read_root():
    return {"message": "Welcome to ASR, TTS & Digital Human API."}

@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """
    上传音频文件进行识别
    """
    if asr_service is None:
        raise HTTPException(status_code=500, detail="ASR Service not initialized")

    allowed_extensions = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm"}
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext and file_ext not in allowed_extensions:
        print(f"Warning: Uncommon file extension {file_ext}, but will attempt to process.")

    try:
        contents = await file.read()
        
        if not contents:
            raise HTTPException(status_code=400, detail="Empty file uploaded")

        text = asr_service.recognize(contents)
        
        return {
            "filename": file.filename,
            "text": text,
            "status": "success"
        }

    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)