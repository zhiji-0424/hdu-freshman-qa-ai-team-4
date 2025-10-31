import time
from openai import OpenAI
import ai_apis

# 初始化客户端
client = OpenAI(api_key=ai_apis.api_key, base_url="https://api.deepseek.com")

def chat_with_streaming(messages, max_tokens=2048):
    """
    使用流式传输与DeepSeek聊天
    """
    try:
        # 创建流式响应
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.7,
            stream=True  # 启用流式传输
        )
        
        print("DeepSeek: ", end="", flush=True)
        full_response = ""
        
        # 处理流式响应
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                print(content, end="", flush=True)
                full_response += content
                # 添加微小延迟，使输出更自然
                time.sleep(0.01)
        
        print()  # 换行
        return full_response
        
    except Exception as e:
        print(f"\n发生错误: {e}")
        return None

# 示例使用
if __name__ == "__main__":
    # 定义对话消息
    messages = [
        {"role": "system", "content": "你是一个严谨的科研助手。"},
        {"role": "user", "content": "你好"}
    ]
    
    # print("用户: 请用中文解释一下人工智能的基本概念")
    print("-" * 50)
    
    # 调用流式聊天函数
    response = chat_with_streaming(messages)
    
    print("-" * 50)
    print(f"\n完整响应长度: {len(response)} 字符")