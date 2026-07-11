# 使用 Python 3.11 作为基础镜像
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖（ChromaDB 需要 sqlite3）
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libsqlite3-dev \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制后端代码
COPY app/ ./app/
COPY static/ ./static/
COPY data/ ./data/
COPY chroma_db_scenic/ ./chroma_db_scenic/
COPY sdb.json .

# 创建上传目录
RUN mkdir -p data/uploads

# 暴露端口
EXPOSE 8000

# 设置环境变量（在运行时通过 -e 覆盖）
ARG DASHSCOPE_API_KEY
ENV DASHSCOPE_API_KEY=${DASHSCOPE_API_KEY}
ENV HF_ENDPOINT="https://hf-mirror.com"

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]