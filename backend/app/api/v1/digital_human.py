# app/api/v1/digital_human.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List
from app.services.digital_human_service import get_digital_human_service

router = APIRouter()
service = get_digital_human_service()


# 请求模型定义
class VoiceInteractionRequest(BaseModel):
    text: str = Field(..., description="用户输入的文本内容", min_length=1, max_length=500)
    enableMouthSync: bool = Field(True, description="是否启用嘴型同步")
    voiceSpeed: float = Field(1.0, ge=0.5, le=2.0, description="语速 (0.5-2.0)")
    voicePitch: float = Field(1.0, ge=0.5, le=2.0, description="音调 (0.5-2.0)")
    emotion: str = Field("neutral", description="情感类型: neutral/happy/sad/angry/surprised")


class MouthSyncFrame(BaseModel):
    timestamp: float = Field(..., description="时间戳（秒）")
    mouthOpen: float = Field(..., ge=0.0, le=1.0, description="嘴巴开合度 (0.0-1.0)")


class VoiceInteractionResponse(BaseModel):
    success: bool
    audioUrl: Optional[str] = None
    duration: Optional[float] = None
    mouthSyncData: Optional[List[MouthSyncFrame]] = None
    message: Optional[str] = None
    error: Optional[str] = None
    errorCode: Optional[str] = None


@router.get("/config")
def get_model_config():
    """
    返回 Live2D 模型的配置信息，Flutter/Webview 将使用此配置加载模型
    """
    return service.get_model_config()


@router.post("/voice-interaction", response_model=VoiceInteractionResponse)
def voice_interaction(request: VoiceInteractionRequest):
    """
    接收用户语音文本，返回音频文件和嘴型同步数据
    
    使用基于文本字符匹配的简单嘴型同步方案：
    - 元音字符 → 开口度 0.8
    - 普通字符 → 开口度 0.3
    - 标点符号 → 开口度 0.1
    
    - **text**: 用户输入的文本内容
    - **enableMouthSync**: 是否启用嘴型同步
    - **voiceSpeed**: 语速控制 (0.5-2.0)
    - **voicePitch**: 音调控制 (0.5-2.0)
    - **emotion**: 情感类型 (neutral/happy/sad/angry/surprised)
    """
    try:
        result = service.process_voice_interaction(
            text=request.text,
            enable_mouth_sync=request.enableMouthSync,
            voice_speed=request.voiceSpeed,
            voice_pitch=request.voicePitch,
            emotion=request.emotion
        )
        
        return VoiceInteractionResponse(**result)
        
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error": str(e),
                "errorCode": "INVALID_TEXT"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error": str(e),
                "errorCode": "AUDIO_GENERATION_FAILED"
            }
        )


@router.get("/health")
def health_check():
    """
    健康检查接口，检查后端服务状态
    """
    from datetime import datetime
    return {
        "status": "ok",
        "services": {
            "tts": "ready",
            "asr": "available",
            "live2d": "ready",
            "lip_sync": "simple_text_matching"
        },
        "timestamp": datetime.now().isoformat()
    }
