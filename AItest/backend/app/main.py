from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import chat, digital_human # 导入刚才写的对话路由

app = FastAPI(title="景区数字导览员 API")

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

# 3. 注册业务路由
# 将 chat.py 中定义的接口（/text, /voice）挂载到 /api/v1/chat 路径下
app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(digital_human.router, prefix="/api/v1/digital_human", tags=["digital-human"])

@app.get("/")
async def root():
    return {"message": "景区数字导览员后端服务已启动"}