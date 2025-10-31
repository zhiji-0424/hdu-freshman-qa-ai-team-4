import time
from openai import OpenAI
import ai_apis

client = OpenAI(api_key=ai_apis.api_key, base_url="https://api.deepseek.com")

def chat_with_fancy_streaming(messages, max_tokens=2048):
    """
    带有打字机效果的流式聊天
    """
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.7,
            stream=True
        )
        
        print("🧠 DeepSeek 正在思考...", end="", flush=True)
        time.sleep(1)
        print("\rDeepSeek: ", end="", flush=True)
        
        full_response = ""
        chunk_count = 0
        
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                full_response += content
                chunk_count += 1
                
                # 模拟打字机效果
                for char in content:
                    print(char, end="", flush=True)
                    time.sleep(0.02)  # 控制打字速度
                
                # 每处理10个chunk显示进度
                if chunk_count % 10 == 0:
                    print(f" [已生成 {len(full_response)} 字符]", end="\r", flush=True)
        
        print()  # 最终换行
        print(f"✅ 回答完成，共 {len(full_response)} 字符")
        return full_response
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        return None

# 交互式聊天示例
def interactive_chat():
    """交互式聊天循环"""
    messages = [
        {"role": "system", "content": "你是一个友好且专业的助手。"}
    ]
    
    print("🤖 欢迎使用 DeepSeek 聊天机器人！")
    print("输入 '退出' 或 'quit' 来结束对话\n")
    
    while True:
        user_input = input("👤 你: ").strip()
        
        if user_input.lower() in ['退出', 'quit', 'exit']:
            print("再见！👋")
            break
            
        if not user_input:
            continue
            
        messages.append({"role": "user", "content": user_input})
        
        print()  # 空行
        response = chat_with_fancy_streaming(messages)
        
        if response:
            messages.append({"role": "assistant", "content": response})
        
        print()  # 空行

# 运行示例
if __name__ == "__main__":
    # 单次对话示例
    print("=== 单次对话示例 ===")
    test_messages = [
        {"role": "user", "content": "用中文写一个简短笑话"}
    ]
    chat_with_fancy_streaming(test_messages)
    
    print("\n" + "="*50 + "\n")
    
    # 交互式聊天（取消注释来启用）
    # interactive_chat()