# 使用国内镜像源的基础镜像
FROM registry.cn-hangzhou.aliyuncs.com/google_containers/python:3.11-slim

# 设置工作目录
WORKDIR /app

# 使用阿里云apt源加速系统包安装
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list && \
    sed -i 's/security.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libsqlite3-dev \
    && rm -rf /var/lib/apt/lists/*

# 使用国内pip源
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制应用代码
COPY app/ ./app/
COPY static/ ./static/
COPY data/ ./data/
COPY chroma_db_scenic/ ./chroma_db_scenic/
COPY sdb.json .

# 创建上传目录
RUN mkdir -p data/uploads

# 暴露端口
EXPOSE 8000

# 注意：API密钥应该通过环境变量传入，不要硬编码
ENV DASHSCOPE_API_KEY=${DASHSCOPE_API_KEY}
ENV HF_ENDPOINT="https://hf-mirror.com"

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]