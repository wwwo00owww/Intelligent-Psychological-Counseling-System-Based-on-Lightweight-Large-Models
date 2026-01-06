import random
from typing import List, Tuple, Optional
import time

class MockChatGLMService:
    def __init__(self):
        self.is_initialized = True
        self.device = "mock"
        
    def safe_chat(self, message: str, history: Optional[List[Tuple[str, str]]] = None):
        if history is None:
            history = []
        
        # 模拟思考延迟
        time.sleep(0.3)
        
        # 根据关键词返回不同的回复
        if "心情" in message or "情绪" in message:
            response = "我理解你今天心情不太好，这种感受很正常。能和我多聊聊具体是什么让你感到困扰吗？"
        elif "工作" in message or "压力" in message:
            response = "工作压力确实会让人感到疲惫。你最近工作中有遇到什么特别有挑战的事情吗？"
        elif "焦虑" in message or "紧张" in message:
            response = "缓解焦虑可以尝试深呼吸练习，或者进行一些轻松的运动。你平时有什么放松的方式吗？"
        elif "你好" in message or "hi" in message.lower():
            response = "你好！我是心灵助手，一个AI心理咨询师。我在这里倾听你的感受，提供情感支持。"
        else:
            responses = [
                "感谢你和我分享这些感受。让我们一起来探索如何更好地应对当前的情况。",
                "听起来你正在经历一段困难的时期，但请记住，这种感受是暂时的。",
                "我理解你的处境，很多人都会在类似情况下感到困惑。我们可以一起找找解决方案。",
                "你的感受很重要，我会认真倾听。能告诉我更多细节吗？",
                "面对挑战时，重要的是保持自我关怀。你已经很勇敢地面对这些问题了。"
            ]
            response = random.choice(responses)
        
        # 更新历史
        new_history = history + [(message, response)]
        
        return response, new_history

def get_model_service():
    return MockChatGLMService()