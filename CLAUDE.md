# CLAUDE.md

本文件为 Claude Code (claude.ai/code) 在本仓库中工作时提供指导。

## 项目概述

AI 景区数字导览员 - 基于数字人（Live2D）技术的语音交互助手。

**技术栈**: Python/FastAPI 后端 + Flutter 移动端

## 后端开发

### 启动后端服务
```bash
cd backend
# 需要先设置阿里云 API Key
export DASHSCOPE_API_KEY=<your-api-key>
# 需要设置 HF 镜像以加载向量模型
export HF_ENDPOINT=https://hf-mirror.com
# 启动服务
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### API 文档
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Live2D 模型预览
http://127.0.0.1:8000/static/live2d/player.html

### 运行服务测试
```bash
cd backend
python test_all_services.py
```

### API 接口
- `POST /api/v1/chat/text` - 文本问答
- `POST /api/v1/chat/voice` - 语音问答（支持录音文件上传）
- `GET /api/v1/digital_human/config` - 获取 Live2D 模型配置
- `POST /api/v1/digital_human/lip-sync` - 生成口型同步数据

## 架构

```
backend/
├── app/
│   ├── main.py                 # FastAPI 入口
│   ├── api/v1/
│   │   ├── chat.py            # /api/v1/chat 接口（文本、语音）
│   │   └── digital_human.py   # /api/v1/digital_human 接口
│   └── services/
│       ├── chat_service.py     # 核心编排：ASR → LLM → TTS
│       ├── asr_service.py      # Whisper 语音转文字
│       ├── tts_service.py      # DashScope 文字转语音
│       ├── knowledge_service.py # ChromaDB 向量检索（RAG）
│       └── digital_human_service.py # Live2D 模型配置
├── static/live2d/             # Live2D 模型文件
├── chroma_db_scenic/          # ChromaDB 持久化存储
└── sdb.json                   # 知识库数据
```

### 服务流程
1. **语音输入** → Whisper ASR → 文字
2. **文本查询** → ChromaDB 检索 → 带上下文的 Prompt
3. **Prompt** → DashScope LLM (qwen-plus) → 回答文本
4. **回答文本** → DashScope TTS (qwen3-tts-vd) → 语音回复

### 关键实现细节
- ASR/TTS/Chat 服务使用单例模式（线程安全初始化）
- RAG 检索使用 `paraphrase-multilingual-MiniLM-L12-v2` 向量模型
- ChromaDB collection 名称：`scenic_knowledge`（存储问答对和知识条目）
- HF 镜像必须设置：`HF_ENDPOINT=https://hf-mirror.com`
- LLM 使用 qwen-plus 模型，TTS 使用 qwen3-tts-vd 模型

## 前端 (Flutter)
位于 `plus/` 目录 - Android Studio Flutter 项目，用于移动端应用。
