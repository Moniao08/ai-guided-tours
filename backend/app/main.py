from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
from app.api.v1 import chat, digital_human # 导入刚才写的对话路由

app = FastAPI(
    title="景区数字导览员 API",
    description="基于 Live2D 的数字人语音交互后端服务",
    version="1.0.0",
    docs_url=None,  # 禁用默认 docs
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# 1. 配置 CORS (跨域资源共享)
# 允许前端 App 或浏览器访问后端接口
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # App端开发建议先设为 ["*"] 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. 挂载静态文件目录 (用于存放 Live2D 模型文件)
# 这样访问 http://localhost:8000/static/ 就能看到模型了
app.mount("/static", StaticFiles(directory="static"), name="static")

# 挂载 plus 目录用于 Swagger UI 离线资源（已禁用，使用在线CDN）
# app.mount("/plus", StaticFiles(directory="../plus"), name="plus")

AUDIO_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "uploads")
os.makedirs(AUDIO_DIR, exist_ok=True)

@app.get("/audio/{filename}")
async def serve_audio(filename: str):
    """提供音频文件访问"""
    filepath = os.path.abspath(os.path.join(AUDIO_DIR, filename))
    if os.path.exists(filepath):
        print(f"📁 提供音频文件: {filepath}")
        return FileResponse(filepath, media_type="audio/mpeg")
    print(f"❌ 音频文件不存在: {filepath}")
    return {"error": "音频文件不存在"}

# 自定义 Swagger UI 端点
@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    # 使用在线 CDN 资源，避免依赖本地 plus 目录
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - Swagger UI",
        swagger_js_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.9.0/swagger-ui-bundle.js",
        swagger_css_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.9.0/swagger-ui.css",
        swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png",
    )

# 3. 注册业务路由
# 将 chat.py 中定义的接口（/text, /voice）挂载到 /api/v1/chat 路径下
app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(digital_human.router, prefix="/api/v1/digital-human", tags=["digital-human"])

@app.get("/")
async def root():
    return {"message": "景区数字导览员后端服务已启动"}