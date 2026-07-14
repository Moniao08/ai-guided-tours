# 使用 Python 3.11 bookworm 作为基础镜像（Debian 12）
FROM python:3.11-slim-bookworm

# 设置工作目录
WORKDIR /app

# 安装系统依赖 - 使用清华镜像源
RUN echo "=== 开始配置APT源 ===" && \
    echo "1. 删除所有现有源文件..." && \
    rm -rf /etc/apt/sources.list /etc/apt/sources.list.d/* && \
    echo "2. 写入清华源..." && \
    echo "deb https://mirrors.tuna.tsinghua.edu.cn/debian/ bookworm main contrib non-free" > /etc/apt/sources.list && \
    echo "deb https://mirrors.tuna.tsinghua.edu.cn/debian/ bookworm-updates main contrib non-free" >> /etc/apt/sources.list && \
    echo "deb https://mirrors.tuna.tsinghua.edu.cn/debian-security bookworm-security main contrib non-free" >> /etc/apt/sources.list && \
    echo "3. 显示配置后的源文件..." && \
    cat /etc/apt/sources.list && \
    echo "4. 更新包列表..." && \
    apt-get update && \
    echo "5. 安装基础依赖..." && \
    apt-get install -y \
    gcc \
    g++ \
    libsqlite3-dev \
    ffmpeg \
    libsndfile1 \
    git \
    && echo "6. 清理..." && \
    rm -rf /var/lib/apt/lists/* && \
    echo "=== APT依赖安装完成 ==="

# 复制依赖文件
COPY requirements.txt .

# 安装 Python 依赖 - 使用清华镜像源加速
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安装 Whisper - 使用GitHub镜像代理加速
RUN pip install --no-cache-dir git+https://gh-proxy.org/https://github.com/openai/whisper.git -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制后端代码
COPY app/ ./app/
COPY static/ ./static/
COPY chroma_db_scenic/ ./chroma_db_scenic/
COPY sdb.json .
COPY warmup.py ./

# 创建上传目录
RUN mkdir -p data/uploads

# 暴露端口
EXPOSE 8000

# 设置环境变量（在运行时通过 -e 覆盖）
ARG DASHSCOPE_API_KEY
ENV DASHSCOPE_API_KEY=${DASHSCOPE_API_KEY}
ENV HF_ENDPOINT="https://hf-mirror.com"

# 安装预热脚本依赖
RUN pip install --no-cache-dir requests -i https://pypi.tuna.tsinghua.edu.cn/simple

# 启动命令：先预热，再启动服务
# 使用shell脚本先启动后端，再运行预热脚本
CMD sh -c "uvicorn app.main:app --host 0.0.0.0 --port 8000 & \
    sleep 5 && \
    python warmup.py && \
    wait"