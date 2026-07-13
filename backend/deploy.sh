#!/bin/sh

# ============================================
# 数字导览后端 Docker 部署脚本
# 用法: ./deploy.sh [API密钥]
# 示例: ./deploy.sh "sk-你的API密钥"
# ============================================

set -e  # 遇到错误立即退出

# 颜色定义（如果终端支持）
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的消息
log_info() { echo "${BLUE}[INFO]${NC} $1"; }
log_success() { echo "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo "${RED}[ERROR]${NC} $1"; }

# 显示帮助信息
show_help() {
    echo "数字导览后端 Docker 部署脚本"
    echo ""
    echo "用法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  -k KEY     设置 DashScope API 密钥"
    echo "  -h         显示此帮助信息"
    echo "  -c         清理旧容器和镜像"
    echo "  -b         仅构建镜像，不运行容器"
    echo "  -r         仅运行容器，不构建镜像"
    echo ""
    echo "示例:"
    echo "  $0 -k \"sk-你的API密钥\""
    echo "  $0 -k \"sk-你的API密钥\" -c"
    echo ""
}

# 默认配置
IMAGE_NAME="digital-guide-backend"
IMAGE_TAG="1.0.0"
CONTAINER_NAME="digital-guide"
PORT=8000
DATA_DIR="/home/backend-data"
API_KEY=""
CLEAN_MODE=""
BUILD_ONLY=""
RUN_ONLY=""

# 解析命令行参数
while [ $# -gt 0 ]; do
    case $1 in
        -k)
            API_KEY="$2"
            shift 2
            ;;
        -h)
            show_help
            exit 0
            ;;
        -c)
            CLEAN_MODE="true"
            shift
            ;;
        -b)
            BUILD_ONLY="true"
            shift
            ;;
        -r)
            RUN_ONLY="true"
            shift
            ;;
        *)
            log_error "未知参数: $1"
            show_help
            exit 1
            ;;
    esac
done

# 检查 Docker 是否安装
check_docker() {
    if ! command -v docker > /dev/null 2>&1; then
        log_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi
    
    if ! docker info > /dev/null 2>&1; then
        log_error "Docker 服务未运行，请启动 Docker 服务"
        exit 1
    fi
    
    log_success "Docker 检查通过"
}

# 检查必要文件
check_files() {
    missing_files=""
    
    if [ ! -f "Dockerfile" ]; then
        missing_files="${missing_files}Dockerfile "
    fi
    
    if [ ! -f "requirements.txt" ]; then
        missing_files="${missing_files}requirements.txt "
    fi
    
    if [ ! -d "app" ]; then
        missing_files="${missing_files}app/ "
    fi
    
    if [ ! -d "static" ]; then
        missing_files="${missing_files}static/ "
    fi
    
    if [ ! -d "chroma_db_scenic" ]; then
        log_warning "chroma_db_scenic/ 目录不存在，数据库将为空"
    fi
    
    if [ -n "$missing_files" ]; then
        log_error "缺少必要文件或目录:"
        echo "$missing_files" | tr ' ' '\n' | while read -r file; do
            if [ -n "$file" ]; then
                echo "  - $file"
            fi
        done
        exit 1
    fi
    
    log_success "文件检查通过"
}

# 检查 API 密钥
check_api_key() {
    if [ -z "$API_KEY" ]; then
        if [ -n "$DASHSCOPE_API_KEY" ]; then
            API_KEY="$DASHSCOPE_API_KEY"
            log_info "使用环境变量 DASHSCOPE_API_KEY"
        else
            log_error "请提供 DashScope API 密钥"
            echo "使用方法: $0 -k \"你的API密钥\""
            echo "或设置环境变量: export DASHSCOPE_API_KEY=\"你的API密钥\""
            exit 1
        fi
    fi
    
    # 简单验证 API 密钥格式
    if echo "$API_KEY" | grep -q '^sk-[a-zA-Z0-9]\{32,\}$'; then
        log_success "API 密钥格式正确"
    else
        log_warning "API 密钥格式可能不正确（应以 sk- 开头）"
    fi
}

# 创建数据目录
create_data_dirs() {
    log_info "创建数据目录..."
    
    mkdir -p "$DATA_DIR/uploads" 2>/dev/null || true
    mkdir -p "$DATA_DIR/chroma_db" 2>/dev/null || true
    
    # 设置权限
    chmod -R 777 "$DATA_DIR" 2>/dev/null || true
    
    log_success "数据目录创建完成: $DATA_DIR"
}

# 清理旧容器和镜像
clean_old() {
    log_info "清理旧容器和镜像..."
    
    # 停止并删除容器
    if docker ps -a --format '{{.Names}}' | grep -q "^$CONTAINER_NAME$"; then
        log_info "停止容器: $CONTAINER_NAME"
        docker stop "$CONTAINER_NAME" 2>/dev/null || true
        
        log_info "删除容器: $CONTAINER_NAME"
        docker rm "$CONTAINER_NAME" 2>/dev/null || true
    else
        log_info "容器 $CONTAINER_NAME 不存在"
    fi
    
    # 删除旧镜像
    if docker images --format '{{.Repository}}:{{.Tag}}' | grep -q "^$IMAGE_NAME:$IMAGE_TAG$"; then
        log_info "删除镜像: $IMAGE_NAME:$IMAGE_TAG"
        docker rmi "$IMAGE_NAME:$IMAGE_TAG" 2>/dev/null || true
    else
        log_info "镜像 $IMAGE_NAME:$IMAGE_TAG 不存在"
    fi
    
    log_success "清理完成"
}

# 构建 Docker 镜像
build_image() {
    log_info "开始构建 Docker 镜像..."
    log_info "镜像名称: $IMAGE_NAME:$IMAGE_TAG"
    log_info "这可能需要 15-30 分钟（首次构建需要下载 Whisper 模型）..."
    
    # 构建命令
    if docker build \
        --build-arg DASHSCOPE_API_KEY="$API_KEY" \
        -t "$IMAGE_NAME:$IMAGE_TAG" .; then
        log_success "镜像构建成功！"
        
        # 显示镜像信息
        echo ""
        docker images | grep "$IMAGE_NAME"
        echo ""
    else
        log_error "镜像构建失败"
        exit 1
    fi
}

# 运行 Docker 容器
run_container() {
    log_info "启动 Docker 容器..."
    
    # 检查端口是否被占用
    if netstat -tuln 2>/dev/null | grep -q ":$PORT "; then
        log_warning "端口 $PORT 已被占用，尝试停止占用进程..."
        fuser -k $PORT/tcp 2>/dev/null || true
        sleep 2
    fi
    
    # 运行容器
    if docker run -d \
        --name "$CONTAINER_NAME" \
        --restart always \
        -p "$PORT:8000" \
        -v "$DATA_DIR/uploads:/app/data/uploads" \
        -v "$DATA_DIR/chroma_db:/app/chroma_db_scenic" \
        -e DASHSCOPE_API_KEY="$API_KEY" \
        -e HF_ENDPOINT="https://hf-mirror.com" \
        "$IMAGE_NAME:$IMAGE_TAG"; then
        
        log_success "容器启动成功！"
        log_info "容器名称: $CONTAINER_NAME"
        log_info "映射端口: $PORT -> 8000"
        log_info "数据目录: $DATA_DIR"
    else
        log_error "容器启动失败"
        exit 1
    fi
}

# 检查服务状态
check_status() {
    log_info "检查服务状态..."
    
    # 等待服务启动
    sleep 5
    
    # 检查容器状态
    echo ""
    echo "容器状态:"
    docker ps --filter "name=$CONTAINER_NAME" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    
    # 检查端口监听
    echo ""
    echo "端口监听状态:"
    if netstat -tuln 2>/dev/null | grep -q ":$PORT "; then
        log_success "端口 $PORT 监听正常"
    else
        log_error "端口 $PORT 未监听"
    fi
    
    # 查看最近日志
    echo ""
    echo "最近日志（最后20行）:"
    docker logs --tail 20 "$CONTAINER_NAME" 2>/dev/null || log_warning "无法获取日志"
    
    # 测试 API
    echo ""
    echo "API 测试:"
    if curl -s -o /dev/null -w "%{http_code}" "http://localhost:$PORT/" > /dev/null 2>&1; then
        log_success "API 服务可访问"
        echo "访问地址: http://localhost:$PORT/"
        echo "API 文档: http://localhost:$PORT/docs"
        echo "Live2D 模型: http://localhost:$PORT/static/live2d/player.html"
    else
        log_warning "API 服务暂时不可访问，请稍后重试"
    fi
}

# 主函数
main() {
    echo "==========================================="
    echo "  数字导览后端 Docker 部署脚本"
    echo "==========================================="
    echo ""
    
    # 检查当前目录
    log_info "当前目录: $(pwd)"
    
    # 执行检查
    check_docker
    check_files
    check_api_key
    create_data_dirs
    
    # 清理模式
    if [ "$CLEAN_MODE" = "true" ]; then
        clean_old
        exit 0
    fi
    
    # 构建模式
    if [ "$RUN_ONLY" != "true" ]; then
        clean_old
        build_image
    fi
    
    # 运行模式
    if [ "$BUILD_ONLY" != "true" ]; then
        run_container
        check_status
    fi
    
    echo ""
    echo "==========================================="
    log_success "部署完成！"
    echo "==========================================="
    
    # 显示常用命令
    echo ""
    echo "常用命令:"
    echo "  查看日志: docker logs -f $CONTAINER_NAME"
    echo "  进入容器: docker exec -it $CONTAINER_NAME /bin/bash"
    echo "  重启容器: docker restart $CONTAINER_NAME"
    echo "  停止服务: docker stop $CONTAINER_NAME"
    echo "  删除服务: docker rm $CONTAINER_NAME"
    echo ""
}

# 执行主函数
main "$@"