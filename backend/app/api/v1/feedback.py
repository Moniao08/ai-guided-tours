import os
import requests
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.log_service import get_log_service

router = APIRouter()

class FeedbackRequest(BaseModel):
    """反馈请求"""
    user_id: str
    session_id: str
    query: str
    feedback: int  # 1=点赞, -1=点踩, 0=取消

class FeedbackResponse(BaseModel):
    """反馈响应"""
    success: bool
    message: str

@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """
    提交用户反馈
    """
    try:
        log_service = get_log_service()

        # 根据反馈类型设置情感
        sentiment = None
        rating = None

        if request.feedback == 1:
            sentiment = "positive"
            rating = 5
        elif request.feedback == -1:
            sentiment = "negative"
            rating = 1

        # 如果是取消反馈（feedback=0），不更新
        if request.feedback != 0:
            # 保存反馈到 Java 后端
            log_service.save_chat_log(
                user_id=request.user_id,
                session_id=request.session_id,
                query=request.query,
                answer="[用户反馈]",
                sentiment=sentiment,
                rating=rating
            )

        return FeedbackResponse(
            success=True,
            message="反馈已提交" if request.feedback != 0 else "反馈已取消"
        )

    except Exception as e:
        print(f"[Feedback API] Error: {e}")
        raise HTTPException(status_code=500, detail=f"Feedback Error: {str(e)}")