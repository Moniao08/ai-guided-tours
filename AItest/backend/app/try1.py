from openai import OpenAI
import os

client = OpenAI(
    # 如果没有配置环境变量，请用阿里云百炼API Key替换：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

def chat_with_thinking():
    print("欢迎使用 Qwen 聊天机器人 (支持思维链显示)。输入 'exit' 或 'quit' 退出。\n")
    
    while True:
        # 1. 从用户输入获取问题
        user_input = input("用户: ")
        
        if user_input.lower() in ['exit', 'quit']:
            print("再见！")
            break
            
        if not user_input.strip():
            continue

        messages = [{"role": "user", "content": user_input}]
        
        try:
            completion = client.chat.completions.create(
                model="qwen3.6-plus",  # 您可以按需更换为其它深度思考模型
                messages=messages,
                extra_body={"enable_thinking": True},
                stream=True
            )
            
            is_answering = False  # 是否进入回复阶段
            print("\n" + "=" * 20 + "思考过程" + "=" * 20)
            
            for chunk in completion:
                delta = chunk.choices[0].delta
                # 处理思维链内容 (Reasoning Content)
                if hasattr(delta, "reasoning_content") and delta.reasoning_content is not None:
                    if not is_answering:
                        print(delta.reasoning_content, end="", flush=True)
                
                # 处理正式回复内容 (Content)
                if hasattr(delta, "content") and delta.content:
                    if not is_answering:
                        print("\n" + "=" * 20 + "完整回复" + "=" * 20)
                        is_answering = True
                    print(delta.content, end="", flush=True)
            
            print("\n") # 每次回答结束后换行

        except Exception as e:
            print(f"\n发生错误: {str(e)}")

if __name__ == "__main__":
    chat_with_thinking()