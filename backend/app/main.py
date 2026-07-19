from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
import threading
import time
from app.api.v1 import chat, digital_human, knowledge, feedback # 导入业务路由
from app.services.asr_service import get_asr_service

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

# ASR服务状态跟踪（按需加载，节省内存）
asr_service_ready = False
asr_service_error = None

# 内存优化：默认不预加载模型，按需加载
# 如果需要预加载（需要更多内存），将下面的变量改为True
PRELOAD_ASR_MODEL = False

@app.on_event("startup")
async def startup_event():
    """
    应用启动时按需加载ASR模型，节省内存
    """
    global asr_service_ready, asr_service_error
    
    if PRELOAD_ASR_MODEL:
        print("[Startup] Preloading ASR model in background...")
        
        def load_asr_model():
            global asr_service_ready, asr_service_error
            try:
                # 使用tiny模型减少内存占用（2GB内存限制）
                # tiny: ~75MB, base: ~150MB, small: ~500MB
                service = get_asr_service(model_name="tiny")
                asr_service_ready = True
                print("[Startup] ASR model (tiny) preloaded successfully!")
            except Exception as e:
                asr_service_error = str(e)
                print(f"[Startup] ASR model preload failed: {e}")
        
        # 在后台线程中加载模型，避免阻塞应用启动
        load_thread = threading.Thread(target=load_asr_model)
        load_thread.daemon = True
        load_thread.start()
    else:
        print("[Startup] ASR model will be loaded on-demand to save memory")

@app.get("/health")
async def health_check():
    """
    健康检查端点，返回服务状态
    """
    status = {
        "status": "healthy" if asr_service_ready else "degraded",
        "asr_service_ready": asr_service_ready,
        "asr_service_error": asr_service_error,
        "timestamp": time.time()
    }
    return status

# 3. 注册业务路由
# 将 chat.py 中定义的接口（/text, /voice）挂载到 /api/v1/chat 路径下
app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(digital_human.router, prefix="/api/v1/digital-human", tags=["digital-human"])
app.include_router(knowledge.router, prefix="/api/v1/knowledge", tags=["knowledge"])
app.include_router(feedback.router, prefix="/api/v1/chat", tags=["feedback"])

@app.get("/")
async def root():
    return {"message": "景区数字导览员后端服务已启动"}