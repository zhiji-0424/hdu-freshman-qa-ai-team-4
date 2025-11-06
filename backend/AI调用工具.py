from openai import OpenAI
import json

# 1. 初始化OpenAI客户端
api_key = "sk-c60408d989f34dd9848a56c6331831b9"
client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

# 定义一个可供模型调用的外部函数
def select_photos(id: str):
    """
    选择一张图片
    """
    print(f"====图片id:{id}")
    return f"选择了图片{id}。"

# 描述我们提供的函数，让模型能够理解
tools = [
    {
        "type": "function",
        "function": {
            "name": "select_photos",
            "description": "为用户选择并呈现合适的参考图片",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "string",
                        "enum": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "30", "31", "32", "33", "34", "35", "36", "37", "38", "39", "40", "41", "42", "43", "44", "45", "46"],
                        "description": "图片ID,1:美味的食堂,2:厕所,3:宿舍地板,4:洗衣机,5:图书馆",
                    }
                },
                "required": ["id"],
            },
        },
    }
]

# 4. 与模型对话，并处理函数调用
messages = [{'role': 'user', 'content': '洗衣机怎么用'}, {'role': 'assistant', 'content': '宿舍的洗衣机使用很方便哦！只需要用微信扫描洗衣机上的二维码，进入“佰图洗衣”小程序，然后选择你需要的洗衣规格就可以啦~ 墙上也贴有详细的使用说明，操作起来很简单！'}, {'role': 'system', 'content': '当前时间:2025-11-06 22:14:39'}, {'role': 'system', 'content': '你可以调用工具呈现图片。'}, {'role': 'user', 'content': '浴室也有二维码，那个是干什么的，我看看照片?还有图书馆在哪'}]
# messages.append({"role": "assistant", "content": ""})  # 用户提问
# messages.append({"role": "user", "content": "给出食堂、洗衣机的照片"})

# 发送请求到模型
print(messages)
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
    messages.append(response_message)  # 首先追加模型的上一条回复（其中包含了函数调用请求）
    for tool_call in response_message.tool_calls:
        function_name = tool_call.function.name
        function_args = json.loads(tool_call.function.arguments)

        # 根据函数名，调用我们本地对应的函数
        if function_name == "select_photos":
            function_response = select_photos(
                id=function_args.get("id")
            )

        # 6. 将函数执行的结果作为一条新消息追加到对话历史中
        messages.append(
            {
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": function_name,
                "content": function_response,  # 这里是函数执行后返回的真实结果
            }
        )

    # 7. 将包含函数执行结果的完整对话历史再次发送给模型，让模型生成面向用户的友好回答
    print(messages)
    second_response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
    )
    
    # 打印模型的最终回复
    print(second_response.choices[0].message.content)
else:
    # 如果模型没有调用函数，直接打印其回复
    print(response_message.content)