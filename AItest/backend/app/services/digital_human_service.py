# digital_human_service.py
import os

class DigitalHumanService:
    def __init__(self):
        self.base_url = "/static/live2d"
        # 【修正】改为实际的模型文件夹名称
        self.model_name = "mark_free_zh" 
        # 注意：这里返回的路径是给前端 JS 用的，如果前端硬编码了，这个暂时不影响显示
        self.model_path = f"{self.base_url}/{self.model_name}/runtime/mark_free_t04.model3.json"

    def get_model_config(self):
        return {
            "model_path": self.model_path,
            "motions": ["Idle", "TapBody"], # 根据实际 motion 文件夹修改
            "expressions": []
        }

    def generate_lip_sync(self, audio_path: str):
        print(f"正在为音频分析口型: {audio_path}")
        return [
            {"time": 0.0, "value": 0},
            {"time": 0.5, "value": 0.8},
            {"time": 1.0, "value": 0}
        ]

digital_human_service = None

def get_digital_human_service():
    global digital_human_service
    if digital_human_service is None:
        digital_human_service = DigitalHumanService()
    return digital_human_service