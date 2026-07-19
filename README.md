# 灵山胜境数字导览系统部署手册

## 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        用户端 (Flutter APP)                      │
│                    d:\AndroidStudioProjects\frontend            │
└─────────────────────────────┬───────────────────────────────────┘
                              │ HTTP/WebSocket
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Python 后端服务 (端口 8000)                   │
│                         e:\AItest\backend                        │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐            │
│  │  Chat   │  │ Digital │  │Knowledge│  │Feedback │            │
│  │   API   │  │  Human  │  │   API   │  │   API   │            │
│  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘            │
│       │            │            │            │                  │
│       └────────────┴────────────┴────────────┘                  │
│                         │                                       │
│              ┌──────────┴──────────┐                           │
│              │  ChromaDB 向量数据库 │                           │
│              └─────────────────────┘                           │
└─────────────────────────────┬───────────────────────────────────┘
                              │ HTTP (保存聊天记录)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Java 管理后台 (端口 8081)                       │
│                       e:\admin-backend                           │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐            │
│  │Dashboard│  │Knowledge│  │Analytics│  │ ChatLog │            │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘            │
│                         │                                       │
│              ┌──────────┴──────────┐                           │
│              │    MySQL 数据库      │                           │
│              └─────────────────────┘                           │
└─────────────────────────────────────────────────────────────────┘
```

## 环境要求

| 组件 | 要求 | 说明 |
|------|------|------|
| Java | JDK 8+ | 运行管理后台 |
| Python | 3.11+ | 运行数字人后端 |
| Flutter | 3.x | 构建移动端 APP |
| MySQL | 5.7+ | 数据存储 |
| Docker | 20.x+ | 容器化部署 (可选) |

---

## 一、本地开发环境部署

### 1.1 启动 MySQL 数据库

```bash
# 启动 MySQL 服务
net start mysql

# 创建数据库并初始化数据
mysql -u root -p < e:\admin-backend\sql\init.sql
```

### 1.2 启动 Python 后端 (端口 8000)

```bash
cd e:\AItest\backend

# 安装依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 启动服务
python -m uvicorn app.main:app --reload --port 8000
```

**验证服务是否启动成功：**
- 访问 http://localhost:8000/docs 查看 API 文档
- 访问 http://localhost:8000/static/live2d/player.html 查看 Live2D 演示

### 1.3 启动 Java 管理后台 (端口 8081)

```bash
cd e:\admin-backend

# 启动服务
mvn spring-boot:run
```

**验证服务是否启动成功：**
- 访问 http://localhost:8081/admin/login
- 默认账号：`admin` / `<请自行设置强密码，见 README>`

### 1.4 启动 Flutter 开发服务器

```bash
cd d:\AndroidStudioProjects\frontend

# 运行应用
flutter run

# 或者构建 APK
flutter build apk --debug
```

---

## 二、Docker 部署 (推荐)

### 2.1 部署 Python 后端

```bash
cd e:\AItest\backend

# 使用部署脚本 (需要提供 DashScope API 密钥)
./deploy.sh -k "sk-your-api-key"

# 或使用 Docker 直接运行
docker build -t digital-guide-backend .
docker run -d --name digital-guide -p 8000:8000 -e DASHSCOPE_API_KEY="sk-your-api-key" digital-guide-backend
```

### 2.2 部署 Java 管理后台

```bash
cd e:\admin-backend

# 构建 JAR 包
mvn clean package -DskipTests

# 运行 JAR 包
java -jar target/admin-backend-1.0.0.jar
```

---

## 三、系统功能说明

### 3.1 管理后台功能 (http://localhost:8081/admin)

| 页面 | 功能 |
|------|------|
| 数据大屏 | 展示服务人次、热门问题、满意度等核心数据 |
| 知识库管理 | 上传/编辑景区讲解词，支持同步到向量数据库 |
| 游客分析 | 情感趋势、关注点分析、服务建议 |
| 交互记录 | 查看用户问答历史 |
| 系统设置 | 系统信息查看 |

### 3.2 Python 后端 API

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/v1/chat/text` | POST | 文本问答 |
| `/api/v1/chat/voice` | POST | 语音问答 |
| `/api/v1/chat/feedback` | POST | 用户反馈 |
| `/api/v1/knowledge/rebuild` | POST | 重建知识库 |
| `/api/v1/knowledge/status` | GET | 知识库状态 |

### 3.3 Flutter 移动端

- 文本对话输入
- 语音输入 (长按录音)
- 知识分类快捷标签
- 回答反馈 (点赞/点踩)
- 语音播放

---

## 四、数据流程说明

### 4.1 用户提问流程

```
用户 (Flutter) → Python /api/v1/chat/text
    ↓
知识库检索 (ChromaDB) + LLM 生成回答
    ↓
保存聊天记录 → Java /api/chat-logs/save → MySQL chat_logs 表
    ↓
返回回答给用户
```

### 4.2 反馈流程

```
用户点击 👍/👎 → Python /api/v1/chat/feedback
    ↓
保存反馈 (sentiment: positive/negative, rating: 5/1)
    ↓
Java 管理后台 analytics 页面统计展示
```

### 4.3 知识库更新流程

```
管理员在管理后台上传/编辑知识
    ↓
保存到 MySQL knowledge_base 表
    ↓
点击"重建知识库"按钮
    ↓
Java 调用 Python /api/v1/knowledge/rebuild
    ↓
Python 同步到 ChromaDB 向量数据库
```

---

## 五、常见问题

### 5.1 图表不显示
- 检查 MySQL 数据库是否有数据
- 检查浏览器控制台是否有错误

### 5.2 知识库检索无结果
- 点击"重建知识库"按钮同步数据
- 检查 ChromaDB 是否正常

### 5.3 Flutter APK 构建失败
- 以管理员身份运行 Android Studio
- 检查 Flutter 和 Android SDK 配置

### 5.4 Python 后端无法启动
- 检查 API 密钥是否正确配置
- 检查端口 8000 是否被占用

---

## 六、目录结构

```
e:\AItest\
├── admin-backend\          # Java 管理后台 (Spring Boot)
│   ├── src\                # 源代码
│   ├── sql\                # 数据库初始化脚本
│   └── pom.xml             # Maven 配置
│
├── backend\                # Python 数字人后端 (FastAPI)
│   ├── app\                # 应用代码
│   │   ├── api\            # API 接口
│   │   └── services\       # 业务服务
│   ├── static\             # 静态资源 (Live2D)
│   ├── chroma_db_scenic\   # 向量数据库
│   ├── Dockerfile          # Docker 配置
│   └── deploy.sh           # 部署脚本
│
└── frontend\               # Flutter 移动端 (d:\AndroidStudioProjects\frontend)
    ├── lib\                # Dart 代码
    └── android\            # Android 配置
```

---

## 七、技术栈

| 层级 | 技术 |
|------|------|
| 前端 (移动端) | Flutter, Dart |
| 前端 (管理后台) | Thymeleaf, Bootstrap, ECharts |
| 后端 (管理后台) | Java, Spring Boot, MyBatis |
| 后端 (数字人) | Python, FastAPI, ChromaDB |
| AI | 通义千问 (DashScope), Whisper, Edge-TTS |
| 数据库 | MySQL, ChromaDB (向量) |
| 部署 | Docker, Maven |

---

## 八、其他问题

如有问题，请检查：
1. MySQL 服务是否正常运行
2. Java 和 Python 服务端口是否冲突
3. API 密钥是否正确配置
4. 数据库是否已初始化