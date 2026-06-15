import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)


def test_tts():
    print("\n--- 4. 测试 TTS Service ---")
    try:
        from app.services.tts_service import get_tts_service
        service = get_tts_service()

        text = "你好，欢迎使用景区导览服务。"
        audio_bytes = service.synthesize(text, voice="qwen-tts-vd-bailian-voice-20260428184758023-9f94")

        output_file = os.path.join(BASE_DIR, "test_tts_output.mp3")
        with open(output_file, 'wb') as f:
            f.write(audio_bytes)
        print(f"✅ TTS 合成成功，已保存至: {output_file}")
    except Exception as e:
        print(f"❌ TTS 测试失败: {e}")
        import traceback
        traceback.print_exc()

test_tts()