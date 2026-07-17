import os
import uuid
import hashlib
from typing import Dict, List
from datetime import datetime
from mutagen.mp3 import MP3
from app.services.tts_service import get_tts_service

class DigitalHumanService:
    def __init__(self):
        self.base_url = "/static/live2d"
        self.model_name = "1113"
        self.model_path = f"{self.base_url}/{self.model_name}/16.model3.json"
        
        # 音频存储目录
        self.audio_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "uploads")
        os.makedirs(self.audio_dir, exist_ok=True)
        
        # TTS缓存
        self.tts_cache = {}
        
        # 中文元音字符（开口度大）
        self.chinese_vowels_open = set('啊阿哦呃咦呜于安恩昂哎奥欧爱衣优')
        
        # 中文半元音/鼻音（开口度中等）
        self.chinese_vowels_medium = set('嗯呣诶唷')
        
        # 英文元音字符
        self.english_vowels_open = set('aeiouAEIOU')
        
        # 标点符号（开口度小）
        self.punctuation = set('.,!??.!?,;:、。！？，；：')
        
        # 获取TTS服务实例
        self.tts_service = get_tts_service()

    def get_model_config(self):
        return {
            "model_path": self.model_path,
            "motions": ["Idle", "Tap", "FlickDown", "FlickUp"],
            "expressions": [],
            "parameters": [
                {
                    "name": "ParamMouthOpenY",
                    "min": 0.0,
                    "max": 1.0,
                    "default": 0.0,
                    "description": "嘴巴开合度"
                },
                {
                    "name": "ParamMouthForm",
                    "min": -1.0,
                    "max": 1.0,
                    "default": 0.0,
                    "description": "嘴部变形"
                },
                {
                    "name": "ParamEyeLOpen",
                    "min": 0.0,
                    "max": 1.0,
                    "default": 1.0,
                    "description": "左眼开合度"
                },
                {
                    "name": "ParamEyeROpen",
                    "min": 0.0,
                    "max": 1.0,
                    "default": 1.0,
                    "description": "右眼开合度"
                }
            ]
        }

    def _get_cache_key(self, text: str, emotion: str, speed: float) -> str:
        """生成缓存键"""
        content = f"{text}_{emotion}_{speed}"
        return hashlib.md5(content.encode()).hexdigest()

    def _generate_tts_audio(self, text: str, output_file: str, voice: str = None) -> float:
        """
        使用DashScope TTS生成音频
        :param text: 要转换的文本
        :param output_file: 输出文件路径
        :param voice: 声音ID（可选）
        :return: 音频时长（秒）
        """
        try:
            # 调用TTS服务生成音频字节数据
            audio_bytes = self.tts_service.synthesize(text, voice=voice)
            
            # 保存音频文件
            with open(output_file, 'wb') as f:
                f.write(audio_bytes)
            
            # 获取实际音频时长
            try:
                audio = MP3(output_file)
                duration = audio.info.length
                print(f"⏱️ 实际音频时长: {duration}秒")
            except Exception as e:
                # 如果获取失败，回退到估算
                duration = len(text) / 4.0
                print(f"⚠️ 获取音频时长失败，使用估算: {duration}秒")
            
            return round(duration, 2)
            
        except Exception as e:
            raise Exception(f"TTS音频生成失败: {str(e)}")

    def generate_mouth_sync(self, text: str, duration: float) -> List[Dict]:
        """
        基于文本字符匹配生成嘴型同步数据（简单高效方案）
        
        规则：
        - 元音字符：开口度 0.8（大）
        - 普通字符：开口度 0.3（中）
        - 标点符号：开口度 0.1（小）
        - 空白/结束：开口度 0.0（闭合）
        
        :param text: 文本内容
        :param duration: 音频时长（秒）
        :return: 嘴型同步数据数组，每100ms一帧
        """
        if not text or duration <= 0:
            return []
        
        frames = []
        frame_interval = 0.1  # 每100ms一帧
        frame_count = max(1, int(duration / frame_interval))
        
        for i in range(frame_count):
            timestamp = round(i * frame_interval, 2)
            
            # 计算当前应该处理的字符位置（均匀分布）
            char_index = min(int((i / frame_count) * len(text)), len(text) - 1)
            
            if 0 <= char_index < len(text):
                char = text[char_index]
                
                # 判断字符类型并设置开口度
                if char in self.chinese_vowels_open or char in self.english_vowels_open:
                    # 元音 - 开口大
                    mouth_open = 0.8
                elif char in self.chinese_vowels_medium:
                    # 半元音/鼻音 - 开口中等
                    mouth_open = 0.5
                elif char in self.punctuation or char.isspace():
                    # 标点符号或空格 - 开口小
                    mouth_open = 0.1
                else:
                    # 其他字符（辅音等）- 开口中小
                    mouth_open = 0.3
            else:
                # 超出文本范围 - 闭合
                mouth_open = 0.0
            
            frames.append({
                "timestamp": timestamp,
                "mouthOpen": round(mouth_open, 2)
            })
        
        return frames

    def process_voice_interaction(
        self,
        text: str,
        enable_mouth_sync: bool = True,
        voice_speed: float = 1.0,
        voice_pitch: float = 1.0,
        emotion: str = "neutral"
    ) -> Dict:
        """
        处理语音交互请求（使用简单文本匹配方案）
        
        :param text: 用户输入文本
        :param enable_mouth_sync: 是否启用嘴型同步
        :param voice_speed: 语速 (0.5-2.0)
        :param voice_pitch: 音调 (0.5-2.0)
        :param emotion: 情感类型
        :return: 包含音频URL、时长和嘴型数据的字典
        """
        # 参数验证
        if not text or not text.strip():
            raise ValueError("文本内容不能为空")
        
        if len(text) > 500:
            raise ValueError("文本长度不能超过500字符")
        
        if not (0.5 <= voice_speed <= 2.0):
            raise ValueError("语速范围必须在0.5-2.0之间")
        
        if not (0.5 <= voice_pitch <= 2.0):
            raise ValueError("音调范围必须在0.5-2.0之间")
        
        valid_emotions = ["neutral", "happy", "sad", "angry", "surprised"]
        if emotion not in valid_emotions:
            raise ValueError(f"情感类型必须是以下之一: {valid_emotions}")
        
        # 检查缓存
        cache_key = self._get_cache_key(text, emotion, voice_speed)
        if cache_key in self.tts_cache:
            cached_data = self.tts_cache[cache_key]
            return {
                "success": True,
                "audioUrl": cached_data['audioUrl'],
                "duration": cached_data['duration'],
                "mouthSyncData": cached_data.get('mouthSyncData', []) if enable_mouth_sync else [],
                "message": "处理成功（缓存）"
            }
        
        # 生成音频文件
        filename = f"response_{uuid.uuid4().hex}.mp3"
        filepath = os.path.join(self.audio_dir, filename)
        
        try:
            # 根据情感选择声音
            voice_map = {
                "neutral": "qwen-tts-vd-bailian-voice-20260428184758023-9f94",
                "happy": "qwen-tts-vd-bailian-voice-20260428184758023-9f94",
                "sad": "qwen-tts-vd-bailian-voice-20260428184758023-9f94",
                "angry": "qwen-tts-vd-bailian-voice-20260428184758023-9f94",
                "surprised": "qwen-tts-vd-bailian-voice-20260428184758023-9f94"
            }
            
            voice = voice_map.get(emotion, "qwen-tts-vd-bailian-voice-20260428184758023-9f94")
            
            # 生成TTS音频
            duration = self._generate_tts_audio(text.strip(), filepath, voice)
            
            # 生成嘴型同步数据（简单文本匹配方案）
            mouth_sync_data = []
            if enable_mouth_sync:
                mouth_sync_data = self.generate_mouth_sync(text, duration)
            
            # 构建音频URL（Android模拟器使用10.0.2.2访问宿主机）
            audio_url = f"http://10.0.2.2:8000/audio/{filename}"
            
            # 缓存结果
            self.tts_cache[cache_key] = {
                "audioUrl": audio_url,
                "duration": duration,
                "mouthSyncData": mouth_sync_data,
                "created_at": datetime.now()
            }
            
            return {
                "success": True,
                "audioUrl": audio_url,
                "duration": duration,
                "mouthSyncData": mouth_sync_data,
                "message": "处理成功"
            }
            
        except Exception as e:
            # 如果生成失败，删除可能的临时文件
            if os.path.exists(filepath):
                os.remove(filepath)
            raise Exception(f"音频生成失败: {str(e)}")

    def cleanup_old_audio(self, max_age: int = 86400):
        """
        清理过期音频文件（默认24小时）
        :param max_age: 最大存活时间（秒）
        """
        now = datetime.now().timestamp()
        for filename in os.listdir(self.audio_dir):
            filepath = os.path.join(self.audio_dir, filename)
            if os.path.isfile(filepath):
                file_mtime = os.path.getmtime(filepath)
                if now - file_mtime > max_age:
                    try:
                        os.remove(filepath)
                    except Exception as e:
                        print(f"删除过期音频文件失败: {filepath}, 错误: {e}")


digital_human_service = None

def get_digital_human_service():
    global digital_human_service
    if digital_human_service is None:
        digital_human_service = DigitalHumanService()
    return digital_human_service