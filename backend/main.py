from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from typing import Optional, List, Tuple
import uvicorn
import logging
from datetime import datetime

# 导入模型服务 - 使用模拟服务
from model_service_mock import get_model_service

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="智能心理咨询系统API",
    description="基于轻量化大模型的智能心理咨询系统",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据模型
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    history: Optional[List[Tuple[str, str]]] = None  # 重要：添加这一行

class ChatResponse(BaseModel):
    message: str
    session_id: str
    history: List[Tuple[str, str]]
    response_time: float

class SystemStatus(BaseModel):
    status: str
    model_loaded: bool
    device: str
    timestamp: str

# 测试路由
@app.get("/")
async def root():
    return {"message": "欢迎使用智能心理咨询系统API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "psych-ai-system"}

@app.get("/api/status")
async def system_status():
    """获取系统状态"""
    try:
        model_service = get_model_service()
        return SystemStatus(
            status="running",
            model_loaded=model_service.is_initialized,
            device=str(model_service.device) if model_service.device else "未初始化",
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        return SystemStatus(
            status="error",
            model_loaded=False,
            device="error",
            timestamp=datetime.now().isoformat()
        )

# 心理咨询路由
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """心理咨询对话接口"""
    start_time = datetime.now()
    
    try:
        # 获取模型服务
        model_service = get_model_service()
        
        # 安全检查
        if not request.message or not request.message.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="消息内容不能为空"
            )
        
        # 调用模型生成回复 - 注意：现在使用 request.history
        response, new_history = model_service.safe_chat(
            message=request.message,
            history=request.history  # 使用 request.history
        )
        
        # 计算响应时间
        response_time = (datetime.now() - start_time).total_seconds()
        
        # 生成会话ID（如果未提供）
        session_id = request.session_id or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        logger.info(f"对话完成 - 用户消息: {request.message[:50]}... - 响应时间: {response_time:.2f}s")
        
        return ChatResponse(
            message=response,
            session_id=session_id,
            history=new_history,
            response_time=response_time
        )
        
    except Exception as e:
        logger.error(f"对话处理失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,  # 使用正确的 status 模块
            detail=f"对话处理失败: {str(e)}"
        )

# 用户相关路由（占位符）
@app.post("/api/auth/register")
async def register(user: UserCreate):
    """用户注册（待实现）"""
    logger.info(f"用户注册: {user.username}")
    return {"message": "注册成功", "username": user.username}

@app.post("/api/auth/login")
async def login(user: UserLogin):
    """用户登录（待实现）"""
    logger.info(f"用户登录: {user.username}")
    return {"message": "登录成功", "token": "jwt_token_placeholder"}

# 启动应用
if __name__ == "__main__":
    print("=" * 50)
    print("智能心理咨询系统后端启动中...")
    print("API文档: http://localhost:8000/docs")
    print("模拟模式: 使用 MockChatGLMService")
    print("=" * 50)
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )