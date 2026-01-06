# 基于轻量化大模型的智能心理咨询系统

## 项目概述

本项目是一套基于轻量化大模型（ChatGLM 3-1.5B）的智能心理咨询系统，为用户提供便捷、专业、隐私的心理咨询服务。

## 技术栈

### 后端
- **框架**: FastAPI
- **语言**: Python 3.11+
- **大模型**: ChatGLM 3-1.5B (int4 量化)
- **数据库**: MySQL (待集成)
- **缓存**: Redis (待集成)

### 前端
- **框架**: Vue 3
- **UI库**: Element Plus
- **构建工具**: Vite
- **语言**: TypeScript

### 部署
- **容器化**: Docker (待配置)
- **服务器**: Uvicorn + Nginx

## 项目结构

```
psych-ai-system/
├── backend/                 # 后端服务
│   ├── main.py             # FastAPI 主应用
│   ├── model_service.py    # 大模型服务
│   ├── model_service_mock.py # 模拟服务
│   └── requirements.txt     # Python 依赖
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── views/         # 页面组件
│   │   ├── stores/        # Pinia 状态管理
│   │   └── router/        # 路由配置
│   └── package.json       # Node 依赖
├── docker/                # Docker 配置
├── docs/                  # 文档
└── README.md
```

## 快速开始

### 环境要求
- Python 3.11+
- Node.js 20+
- MySQL 8.0+

### 后端启动

```bash
# 1. 进入后端目录
cd psych-ai-system

# 2. 激活虚拟环境
.venv\Scripts\activate

# 3. 安装依赖
pip install -r backend/requirements.txt

# 4. 启动后端服务
cd backend
python main.py
```

后端 API 文档: http://localhost:8000/docs

### 前端启动

```bash
# 1. 进入前端目录
cd psych-ai-system/frontend

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run dev
```

前端应用: http://localhost:5173

## 功能模块

### 已实现
- ✅ 心理咨询对话
- ✅ 情绪识别
- ✅ 安全检查（危险内容识别）
- ✅ 会话管理（基础）

### 开发中
- 🔄 用户认证系统
- 🔄 数据库集成
- 🔄 心理测评模块

### 待开发
- ⏳ 知识库管理
- ⏳ 系统权限管理
- ⏳ 数据分析和报告
- ⏳ Docker 部署

## API 文档

### 心理咨询接口

**POST** `/api/chat`

请求体:
```json
{
  "message": "我最近压力很大",
  "session_id": "session_001",
  "history": [
    ["你好", "你好，我是心灵助手"]
  ]
}
```

响应:
```json
{
  "message": "我能感受到你的压力...",
  "session_id": "session_001",
  "history": [...],
  "response_time": 1.23
}
```

## 开发规范

### 代码风格
- Python: PEP 8
- JavaScript/TypeScript: ESLint + Prettier
- 提交信息: Conventional Commits

### 分支管理
- `main`: 生产分支
- `develop`: 开发分支
- `feature/*`: 功能分支

## 测试

```bash
# 后端单元测试
pytest backend/tests/

# 前端单元测试
npm run test
```

## 部署

详见 `docker/README.md`

## 许可证

MIT License

## 联系方式

如有问题，请提交 Issue 或 Pull Request。
