import os
import sys
import json

# 添加项目根目录到路径 (确保能导入 app 模块)
# 假设 test_all_services.py 位于 e:\AItest\backend\
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

def get_test_audio_path():
    """
    动态获取测试音频路径，避免硬编码和转义问题
    """
    # 方案 A: 相对路径 (推荐)
    # 假设音频文件在 backend/tests/ 目录下
    relative_path = os.path.join("tests", "ni_hao.mp3")
    full_path = os.path.join(BASE_DIR, relative_path)
    
    
    return full_path

def test_digital_human():
    print("\n--- 1. 测试 Digital Human Service ---")
    try:
        from app.services.digital_human_service import get_digital_human_service
        service = get_digital_human_service()
        config = service.get_model_config()
        print(f"✅ 模型配置获取成功: {config['model_path']}")
        
        # 测试唇形同步
        visemes = service.generate_lip_sync("dummy_audio.wav")
        print(f"✅ 唇形同步数据生成成功: {len(visemes)} 帧")
    except Exception as e:
        print(f"❌ Digital Human 测试失败: {e}")
        import traceback
        traceback.print_exc()

def test_asr():
    print("\n--- 2. 测试 ASR Service ---")
    try:
        from app.services.asr_service import get_asr_service
        service = get_asr_service()
        
        test_file = get_test_audio_path()
        
        if os.path.exists(test_file):
            print(f"正在读取音频文件: {test_file}")
            with open(test_file, 'rb') as f:
                audio_bytes = f.read()
            text = service.recognize(audio_bytes)
            print(f"✅ ASR 识别成功: '{text}'")
        else:
            print(f"⚠️ 跳过 ASR 测试: 未找到文件 {test_file}")
            print("   提示: 请将测试音频放入 tests 文件夹或使用绝对路径")
    except Exception as e:
        print(f"❌ ASR 测试失败: {e}")
        import traceback
        traceback.print_exc()

def test_knowledge_base():
    print("\n--- 3. 测试 Knowledge Base Service ---")
    try:
        from app.services.knowledge_service import KnowledgeBaseRetriever
        # 注意：这里假设 chroma_db_scenic 已建立
        db_path = os.path.join(BASE_DIR, "chroma_db_scenic")
        
        if not os.path.exists(db_path):
            print(f"⚠️ 跳过知识库测试: 未找到数据库目录 {db_path}")
            return

        retriever = KnowledgeBaseRetriever(db_path=db_path)
        
        results = retriever.search(query="故宫开放时间", top_k=1)
        if results:
            print(f"✅ 知识库检索成功: {results[0]['content'][:50]}...")
        else:
            print("⚠️ 知识库检索结果为空 (可能未建立索引)")
    except Exception as e:
        print(f"❌ 知识库测试失败: {e}")
        import traceback
        traceback.print_exc()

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

def test_chat_service():
    print("\n--- 5. 测试 Chat Service (RAG + LLM) ---")
    try:
        from app.services.chat_service import get_chat_service
        service = get_chat_service()
        
        question = "故宫几点开门？"
        answer = service.chat_with_knowledge(question)
        print(f"✅ Chat 回答成功: '{answer[:50]}...'")
        
    except Exception as e:
        print(f"❌ Chat Service 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🚀 开始测试所有服务模块...")
    print(f"📂 当前工作目录: {BASE_DIR}")
    
    # 检查 API Key
    if not os.getenv("DASHSCOPE_API_KEY"):
        print("❌ 错误: 未设置环境变量 DASHSCOPE_API_KEY")
        sys.exit(1)
        
    test_digital_human()
    test_asr()
    test_knowledge_base()
    test_tts()
    test_chat_service()
    
    print("\n🏁 测试完成。")