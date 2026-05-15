# app/api/v1/digital_human.py
from fastapi import APIRouter, HTTPException
from app.services.digital_human_service import get_digital_human_service
import os

router = APIRouter()
service = get_digital_human_service()

@router.get("/config")
def get_model_config():
    """
    返回 Live2D 模型的配置信息，Flutter/Webview 将使用此配置加载模型
    """
    return service.get_model_config()

@router.post("/lip-sync")
def generate_lip_sync(audio_url: str):
    """
    根据音频URL生成口型数据
    """
    # 实际项目中，audio_url 可能是 OSS 路径，需要下载到本地或直接处理
    # 这里假设 audio_url 是相对路径或已处理好的路径
    try:
        visemes = service.generate_lip_sync(audio_url)
        return {"visemes": visemes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))