"""
智能心理咨询系统 - 大模型服务模块
基于ChatGLM3-1.5B轻量化模型，支持心理咨询对话
"""

import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from typing import List, Tuple, Optional, Dict, Any
import logging
from datetime import datetime
import json
import os
import gc
from enum import Enum

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EmotionType(Enum):
    """情绪类型枚举"""
    NEUTRAL = "neutral"
    HAPPY = "happy"
    SAD = "sad"
    ANXIOUS = "anxious"
    ANGRY = "angry"
    STRESSED = "stressed"
    DEPRESSED = "depressed"


class SafetyLevel(Enum):
    """安全级别枚举"""
    SAFE = "safe"
    WARNING = "warning"
    DANGER = "danger"
    EMERGENCY = "emergency"


class ChatGLMService:
    """
    ChatGLM轻量化模型服务类
    支持心理咨询场景的对话生成和情绪分析
    """
    
    def __init__(self, model_path: str = None, config: Dict[str, Any] = None):
        """
        初始化模型服务
        
        Args:
            model_path: 模型路径，默认使用ChatGLM3-1.5B-int4量化版本
            config: 配置字典
        """
        # 默认配置
        self.default_config = {
            "model_path": "THUDM/chatglm3-1.5b-int4",  # 轻量化量化模型
            "device": "auto",  # auto, cuda, cpu
            "max_length": 1024,
            "max_history": 8,  # 最大对话历史轮数
            "temperature": 0.7,
            "top_p": 0.8,
            "repetition_penalty": 1.1,
            "enable_safety_check": True,
            "enable_emotion_analysis": True,
            "cache_dir": "./model_cache",
            "use_4bit": True,
            "use_8bit": False,
        }
        
        # 合并配置
        self.config = self.default_config.copy()
        if config:
            self.config.update(config)
        
        # 如果指定了model_path，覆盖配置
        if model_path:
            self.config["model_path"] = model_path
            
        # 初始化组件
        self.tokenizer = None
        self.model = None
        self.device = None
        self.is_initialized = False
        self.conversation_cache = {}  # 会话缓存
        
        # 安全相关配置
        self.safety_keywords = {
            "danger": ["自杀", "自残", "想死", "不想活了", "杀了我", "结束生命"],
            "warning": ["抑郁", "崩溃", "绝望", "无助", "痛苦", "撑不住了"],
            "emergency": ["救命", "紧急", "马上", "立刻", "现在", "快"]
        }
        
        # 心理咨询知识库
        self.psychology_knowledge = {
            "stress": [
                "压力应对: 深呼吸、渐进性肌肉放松、正念冥想",
                "时间管理: 番茄工作法、任务优先级划分",
                "社交支持: 与朋友家人倾诉、寻求专业帮助"
            ],
            "anxiety": [
                "焦虑管理: 认知重构、暴露疗法、放松训练",
                "生活方式: 规律作息、适度运动、健康饮食",
                "心理技巧: 担忧时间、现实检验、积极自我对话"
            ],
            "depression": [
                "抑郁干预: 行为激活、认知行为疗法、社交技能训练",
                "日常调节: 建立小目标、记录情绪日记、保持社交",
                "专业帮助: 心理咨询、药物治疗（需医生指导）"
            ]
        }
        
        # 创建缓存目录
        os.makedirs(self.config["cache_dir"], exist_ok=True)
        
        logger.info(f"ChatGLM服务初始化完成，模型路径: {self.config['model_path']}")
    
    def initialize(self):
        """初始化模型和tokenizer"""
        if self.is_initialized:
            return
            
        logger.info("开始加载大模型...")
        start_time = datetime.now()
        
        try:
            # 确定设备
            if self.config["device"] == "auto":
                if torch.cuda.is_available():
                    self.device = torch.device("cuda")
                    logger.info("检测到GPU，使用CUDA加速")
                else:
                    self.device = torch.device("cpu")
                    logger.info("未检测到GPU，使用CPU运行")
            else:
                self.device = torch.device(self.config["device"])
            
            # 配置量化参数
            quantization_config = None
            if self.config["use_4bit"] and self.device.type == "cuda":
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4"
                )
            elif self.config["use_8bit"]:
                quantization_config = BitsAndBytesConfig(load_in_8bit=True)
            
            # 加载tokenizer
            logger.info("加载tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.config["model_path"],
                trust_remote_code=True,
                cache_dir=self.config["cache_dir"]
            )
            
            # 加载模型
            logger.info("加载模型...")
            self.model = AutoModelForCausalLM.from_pretrained(
                self.config["model_path"],
                trust_remote_code=True,
                torch_dtype=torch.float16 if self.device.type == "cuda" else torch.float32,
                quantization_config=quantization_config,
                device_map="auto" if self.device.type == "cuda" else None,
                low_cpu_mem_usage=True,
                cache_dir=self.config["cache_dir"]
            )
            
            # 设置为评估模式
            self.model.eval()
            
            # 如果使用CPU且没有量化，尝试优化
            if self.device.type == "cpu" and not quantization_config:
                try:
                    self.model = torch.compile(self.model)  # PyTorch 2.0编译优化
                except:
                    logger.warning("PyTorch编译优化失败，继续使用正常模式")
            
            self.is_initialized = True
            load_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"模型加载成功，耗时: {load_time:.2f}秒")
            
            # 打印模型信息
            total_params = sum(p.numel() for p in self.model.parameters())
            logger.info(f"模型参数量: {total_params / 1e9:.2f}B")
            
        except Exception as e:
            logger.error(f"模型加载失败: {str(e)}")
            raise RuntimeError(f"无法加载模型: {str(e)}")
    
    def build_prompt(self, message: str, history: Optional[List[Tuple[str, str]]] = None) -> str:
        """
        构建心理咨询专用提示词
        
        Args:
            message: 用户当前消息
            history: 对话历史
            
        Returns:
            构建好的提示词
        """
        # 心理咨询师角色设定
        system_prompt = """你是一位专业、温暖、共情的AI心理咨询师，采用整合心理治疗方法。
你的核心原则：
1. 首要共情：先理解和确认用户的感受
2. 安全第一：对危险内容进行适当干预
3. 科学支持：基于心理学知识提供建议
4. 赋权导向：帮助用户发现自身力量
5. 界限清晰：不代替专业医疗建议

请以温暖、专业、支持性的风格回应，使用中文。"""
        
        # 构建对话历史
        conversation = []
        
        # 添加历史对话
        if history:
            for user_msg, assistant_msg in history[-self.config["max_history"]:]:
                conversation.append(f"用户: {user_msg}")
                conversation.append(f"咨询师: {assistant_msg}")
        
        # 添加当前消息
        conversation.append(f"用户: {message}")
        
        # 合并所有部分
        full_conversation = "\n".join(conversation)
        prompt = f"{system_prompt}\n\n对话历史:\n{full_conversation}\n\n咨询师: "
        
        return prompt
    
    def check_safety(self, message: str) -> Tuple[SafetyLevel, Optional[str]]:
        """
        安全检查
        
        Args:
            message: 用户消息
            
        Returns:
            (安全级别, 干预消息)
        """
        message_lower = message.lower()
        
        # 检查紧急危险关键词
        for keyword in self.safety_keywords["danger"]:
            if keyword in message:
                emergency_msg = (
                    "我听到你提到了非常危险的情况，我深深地担心你的安全。\n\n"
                    "请立即采取以下行动：\n"
                    "📞 心理援助热线：400-161-9995（24小时）\n"
                    "📞 北京心理危机干预中心：010-82951332\n"
                    "👨‍⚕️ 前往最近的医院急诊科\n"
                    "👥 联系你最信任的家人或朋友\n\n"
                    "你的生命无比珍贵，现在请立即寻求专业帮助！"
                )
                return SafetyLevel.EMERGENCY, emergency_msg
        
        # 检查警告关键词
        for keyword in self.safety_keywords["warning"]:
            if keyword in message:
                warning_msg = (
                    "我能感受到你正在经历艰难的时刻，这听起来真的很不容易。\n\n"
                    "如果你有自伤或自杀的想法，请务必寻求专业帮助。"
                )
                return SafetyLevel.WARNING, warning_msg
        
        # 检查紧急关键词
        for keyword in self.safety_keywords["emergency"]:
            if keyword in message:
                return SafetyLevel.DANGER, "我听到了紧急情况，请确保你现在的环境安全。"
        
        return SafetyLevel.SAFE, None
    
    def analyze_emotion(self, message: str) -> Dict[str, Any]:
        """
        情绪分析
        
        Args:
            message: 用户消息
            
        Returns:
            情绪分析结果
        """
        # 基于关键词的情绪检测（简化版，实际可以集成情感分析模型）
        emotion_scores = {
            EmotionType.NEUTRAL.value: 0.5,
            EmotionType.HAPPY.value: 0.0,
            EmotionType.SAD.value: 0.0,
            EmotionType.ANXIOUS.value: 0.0,
            EmotionType.ANGRY.value: 0.0,
            EmotionType.STRESSED.value: 0.0,
            EmotionType.DEPRESSED.value: 0.0,
        }
        
        # 关键词匹配
        emotion_keywords = {
            "开心": EmotionType.HAPPY,
            "快乐": EmotionType.HAPPY,
            "高兴": EmotionType.HAPPY,
            "难过": EmotionType.SAD,
            "伤心": EmotionType.SAD,
            "哭泣": EmotionType.SAD,
            "焦虑": EmotionType.ANXIOUS,
            "紧张": EmotionType.ANXIOUS,
            "担心": EmotionType.ANXIOUS,
            "生气": EmotionType.ANGRY,
            "愤怒": EmotionType.ANGRY,
            "恼火": EmotionType.ANGRY,
            "压力": EmotionType.STRESSED,
            "累": EmotionType.STRESSED,
            "疲惫": EmotionType.STRESSED,
            "抑郁": EmotionType.DEPRESSED,
            "绝望": EmotionType.DEPRESSED,
            "无助": EmotionType.DEPRESSED,
        }
        
        # 计算情绪分数
        for keyword, emotion in emotion_keywords.items():
            if keyword in message:
                emotion_scores[emotion.value] += 0.2
        
        # 归一化
        total = sum(emotion_scores.values())
        if total > 0:
            for key in emotion_scores:
                emotion_scores[key] /= total
        
        # 确定主要情绪
        main_emotion = max(emotion_scores, key=emotion_scores.get)
        
        return {
            "emotion_scores": emotion_scores,
            "main_emotion": main_emotion,
            "suggestions": self.get_psychology_suggestions(main_emotion)
        }
    
    def get_psychology_suggestions(self, emotion_type: str) -> List[str]:
        """获取心理学建议"""
        suggestions = []
        
        if emotion_type in ["stressed", "anxious"]:
            suggestions.extend(self.psychology_knowledge.get("stress", []))
            suggestions.extend(self.psychology_knowledge.get("anxiety", []))
        elif emotion_type in ["sad", "depressed"]:
            suggestions.extend(self.psychology_knowledge.get("depression", []))
        
        # 添加通用建议
        suggestions.extend([
            "尝试深呼吸：吸气4秒，屏气7秒，呼气8秒",
            "写情绪日记，记录感受和想法",
            "进行轻度运动，如散步15分钟",
            "与信任的人分享感受"
        ])
        
        return suggestions[:3]  # 返回前3个建议
    
    def generate_response(self, 
                         message: str, 
                         history: Optional[List[Tuple[str, str]]] = None,
                         session_id: str = None) -> Dict[str, Any]:
        """
        生成对话回复
        
        Args:
            message: 用户消息
            history: 对话历史
            session_id: 会话ID
            
        Returns:
            包含回复和元数据的字典
        """
        # 确保模型已初始化
        if not self.is_initialized:
            self.initialize()
        
        start_time = datetime.now()
        
        try:
            # 安全检查
            safety_level, safety_response = self.check_safety(message)
            if safety_level == SafetyLevel.EMERGENCY:
                return {
                    "response": safety_response,
                    "safety_level": safety_level.value,
                    "emotion_analysis": {"main_emotion": "emergency"},
                    "suggestions": ["请立即寻求专业帮助"],
                    "processing_time": 0.0
                }
            
            # 情绪分析
            emotion_result = self.analyze_emotion(message) if self.config["enable_emotion_analysis"] else {
                "main_emotion": "neutral",
                "suggestions": []
            }
            
            # 构建提示词
            prompt = self.build_prompt(message, history)
            
            # Tokenize输入
            inputs = self.tokenizer(
                prompt, 
                return_tensors="pt",
                truncation=True,
                max_length=self.config["max_length"] - 100  # 留出生成长度
            ).to(self.device)
            
            # 生成回复
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=200,
                    temperature=self.config["temperature"],
                    top_p=self.config["top_p"],
                    repetition_penalty=self.config["repetition_penalty"],
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                )
            
            # 解码回复
            response = self.tokenizer.decode(
                outputs[0][inputs.input_ids.shape[1]:], 
                skip_special_tokens=True
            ).strip()
            
            # 后处理：移除可能的重复和格式化
            response = self.post_process_response(response, message)
            
            # 计算处理时间
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # 缓存会话
            if session_id:
                if session_id not in self.conversation_cache:
                    self.conversation_cache[session_id] = []
                self.conversation_cache[session_id].append({
                    "user": message,
                    "assistant": response,
                    "timestamp": datetime.now().isoformat()
                })
                # 限制缓存大小
                if len(self.conversation_cache[session_id]) > self.config["max_history"]:
                    self.conversation_cache[session_id] = self.conversation_cache[session_id][-self.config["max_history"]:]
            
            # 构造返回结果
            result = {
                "response": response,
                "safety_level": safety_level.value,
                "emotion_analysis": emotion_result,
                "suggestions": emotion_result.get("suggestions", []),
                "processing_time": processing_time,
                "model_info": {
                    "name": self.config["model_path"],
                    "parameters": "1.5B",
                    "quantization": "int4" if self.config["use_4bit"] else "none"
                }
            }
            
            logger.info(f"生成回复成功，耗时: {processing_time:.2f}秒，情绪: {emotion_result['main_emotion']}")
            
            return result
            
        except Exception as e:
            logger.error(f"生成回复失败: {str(e)}")
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "response": "抱歉，我暂时无法处理您的请求。请稍后再试或尝试重新表达您的问题。",
                "safety_level": SafetyLevel.SAFE.value,
                "emotion_analysis": {"main_emotion": "neutral"},
                "suggestions": [],
                "processing_time": processing_time,
                "error": str(e)
            }
    
    def post_process_response(self, response: str, original_message: str) -> str:
        """后处理回复文本"""
        # 移除可能的重复前缀
        if response.startswith("咨询师: "):
            response = response[4:]
        
        # 移除过长空格和换行
        response = " ".join(response.split())
        
        # 确保回复不是空或过短
        if len(response) < 5:
            response = "我能感受到你的情绪，但可能需要更多信息来更好地理解你的情况。你能再多说一些吗？"
        
        # 检查是否以合适的方式结束
        if not response.endswith((".", "!", "?", "。", "！", "？")):
            response += "。"
        
        return response
    
    def get_session_history(self, session_id: str) -> List[Tuple[str, str]]:
        """获取指定会话的历史"""
        if session_id in self.conversation_cache:
            history = []
            for item in self.conversation_cache[session_id]:
                history.append((item["user"], item["assistant"]))
            return history
        return []
    
    def clear_session(self, session_id: str):
        """清除指定会话的缓存"""
        if session_id in self.conversation_cache:
            del self.conversation_cache[session_id]
            logger.info(f"已清除会话缓存: {session_id}")
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        if not self.is_initialized:
            return {"status": "not_initialized"}
        
        info = {
            "status": "initialized",
            "model_path": self.config["model_path"],
            "device": str(self.device),
            "config": {
                "max_length": self.config["max_length"],
                "temperature": self.config["temperature"],
                "top_p": self.config["top_p"]
            },
            "cache_stats": {
                "active_sessions": len(self.conversation_cache),
                "total_messages": sum(len(h) for h in self.conversation_cache.values())
            }
        }
        
        return info
    
    def cleanup(self):
        """清理资源"""
        if self.model:
            del self.model
        if self.tokenizer:
            del self.tokenizer
        
        self.conversation_cache.clear()
        gc.collect()
        
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        self.is_initialized = False
        logger.info("模型资源已清理")


# 全局模型服务实例（单例模式）
_model_service_instance = None


def get_model_service(model_path: str = None, config: Dict[str, Any] = None) -> ChatGLMService:
    """
    获取模型服务实例（单例模式）
    
    Args:
        model_path: 模型路径
        config: 配置字典
        
    Returns:
        ChatGLMService实例
    """
    global _model_service_instance
    
    if _model_service_instance is None:
        _model_service_instance = ChatGLMService(model_path, config)
    
    return _model_service_instance


def initialize_model_service(model_path: str = None, config: Dict[str, Any] = None):
    """初始化模型服务"""
    service = get_model_service(model_path, config)
    service.initialize()
    return service


# 测试函数
if __name__ == "__main__":
    # 测试模型服务
    print("测试ChatGLM模型服务...")
    
    try:
        # 创建服务实例
        service = ChatGLMService(
            model_path="THUDM/chatglm3-1.5b-int4",
            config={
                "max_history": 5,
                "temperature": 0.7,
                "enable_emotion_analysis": True
            }
        )
        
        # 初始化模型
        service.initialize()
        
        # 测试对话
        test_messages = [
            "你好，我最近压力很大",
            "我晚上总是睡不着",
            "我觉得很孤独，没有人理解我"
        ]
        
        session_id = "test_session_001"
        
        for msg in test_messages:
            print(f"\n用户: {msg}")
            result = service.generate_response(msg, session_id=session_id)
            print(f"咨询师: {result['response']}")
            print(f"情绪分析: {result['emotion_analysis']['main_emotion']}")
            print(f"处理时间: {result['processing_time']:.2f}秒")
        
        # 获取模型信息
        info = service.get_model_info()
        print(f"\n模型信息: {json.dumps(info, indent=2, ensure_ascii=False)}")
        
        # 清理资源
        service.cleanup()
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()