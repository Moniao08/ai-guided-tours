import time
import os
from typing import List, Optional, Dict
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from app.services.chat_service import get_chat_service
from app.services.log_service import get_log_service

router = APIRouter()

class ChatRequest(BaseModel):
    user_id: str
    session_id: str
    message: str
    user_interests: Optional[List[str]] = []

class MouthSyncFrame(BaseModel):
    timestamp: float = Field(..., description="时间戳（秒）")
    mouthOpen: float = Field(..., ge=0.0, le=1.0, description="嘴巴开合度 (0.0-1.0)")

class ChatResponse(BaseModel):
    response_id: str
    answer: str
    audio_url: Optional[str] = None
    duration: Optional[float] = None
    mouth_sync_data: Optional[List[MouthSyncFrame]] = None

@router.post("/text", response_model=ChatResponse)
async def chat_text(request: ChatRequest):
    """
    文本问答接口
    """
    try:
        service = get_chat_service()
        log_service = get_log_service()

        # 生成用户ID和会话ID（如果未提供）
        user_id = request.user_id if request.user_id else log_service.generate_user_id()
        session_id = request.session_id if request.session_id else log_service.generate_session_id()

        # 调用服务层处理知识库检索和LLM生成
        answer = service.chat_with_knowledge(
            message=request.message,
            user_interests=request.user_interests
        )

        # 保存聊天记录到 Java 后端
        log_service.save_chat_log(
            user_id=user_id,
            session_id=session_id,
            query=request.message,
            answer=answer
        )

        return ChatResponse(
            response_id=f"resp_{session_id}_{int(time.time())}",
            answer=answer,
            audio_url=None
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat Error: {str(e)}")

@router.post("/voice", response_model=ChatResponse)
async def chat_voice(
    user_id: str = Form(...),
    session_id: str = Form(...),
    file: UploadFile = File(...),
    user_interests: Optional[str] = Form(None)
):
    """
    语音问答接口：ASR -> 知识库+LLM -> TTS
    """
    interests_list = []
    if user_interests:
        interests_list = [item.strip() for item in user_interests.split(',') if item.strip()]

    try:
        service = get_chat_service()
        
        # 1. 读取音频文件内容
        audio_bytes = await file.read()
        if not audio_bytes:
            raise HTTPException(status_code=400, detail="Empty audio file")
            
        # 2. 调用服务层处理完整语音流程
        result = service.process_voice_chat(
            audio_bytes=audio_bytes,
            user_interests=interests_list
        )
        
        return ChatResponse(
            response_id=f"resp_{session_id}_{int(time.time())}",
            answer=result['text'],
            audio_url=result['audio_url'],
            duration=result.get('duration'),
            mouth_sync_data=result.get('mouth_sync_data')
        )
        
    except ValueError as e:
        print(f"[Chat API] ValueError: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"[Chat API] Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Voice Chat Error: {str(e)}")