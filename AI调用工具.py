from openai import OpenAI
import json

# 1. 初始化OpenAI客户端
api_key = "sk-c60408d989f34dd9848a56c6331831b9"
client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

# 2. 定义一个可供模型调用的外部函数
def select_photos(id):
    """
    
    
    """
    print(f"调用了工具，id={id}")
    print("================================")
    # 模拟返回一些数据
    r = {
        "photo_id": id
    }
    return json.dumps(r)

# 3. 描述我们提供的函数，让模型能够理解
tools = [
    {
        "type": "function",
        "function": {
            "name": "select_photos",
            "description": "为用户选择并发送合适的参考图片",  # 这个描述很重要，模型据此判断何时调用该函数
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "string",
                        "description": "图片ID,1:美味的食堂,2:厕所,3:宿舍地板,4:洗衣机",
                    }
                },
                "required": ["id"],  # 指定哪些参数是必需的
            },
        },
    }
]

# 4. 与模型对话，并处理函数调用
messages = [{"role": "assistant", "content": "在宿舍使用洗衣机很方便哦!只需要用微信扫描洗衣机上的二维码，进入佰图洗衣”小程序，选择你需要的洗衣规格就可以啦。具体的使用说明也会贴在洗衣机旁边的墙上，操作很简单的!"}]  # 用户提问
messages.append({"role": "user", "content": "根据上面这段话给一个参考照片。"})

# 发送请求到模型
response = client.chat.completions.create(
    model="deepseek-chat",  # 确保使用支持函数调用的模型，如 gpt-3.5-turbo 或 gpt-4
    messages=messages,
    tools=tools,  # 将我们定义的函数列表传给模型
    tool_choice="auto",  # 让模型自动决定是否调用函数以及调用哪个函数
)

response_message = response.choices[0].message
print(response.choices[0].message.content)
print("================================")

# 5. 检查模型是否要求调用函数
if response_message.tool_calls:
    # 通常，模型在一次回复中可能会要求调用多个函数，这里我们遍历处理
    for tool_call in response_message.tool_calls:
        function_name = tool_call.function.name
        function_args = json.loads(tool_call.function.arguments)

        # 根据函数名，调用我们本地对应的函数
        if function_name == "select_photos":
            function_response = select_photos(
                id=function_args.get("id")
            )

        # 6. 将函数执行的结果作为一条新消息追加到对话历史中
        messages.append(response_message)  # 首先追加模型的上一条回复（其中包含了函数调用请求）
        messages.append(
            {
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": function_name,
                "content": function_response,  # 这里是函数执行后返回的真实结果
            }
        )

    # 7. 将包含函数执行结果的完整对话历史再次发送给模型，让模型生成面向用户的友好回答
    second_response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
    )
    
    # 打印模型的最终回复
    print(second_response.choices[0].message.content)
else:
    # 如果模型没有调用函数，直接打印其回复
    print(response_message.content)