# Please install OpenAI SDK first: `pip3 install openai`

from openai import OpenAI
import json

# deepseek API （似乎又挂了 2025年11月3日15点47分）
base_url = "https://api.deepseek.com"
api_key = "sk-c60408d989f34dd9848a56c6331831b9"
model = "deepseek-chat"

# 讯飞星火 API
# base_url = "https://maas-api.cn-huabei-1.xf-yun.com/v1"
# api_key = "sk-bbHeWydRKOKHvHMfDeB10341049b47E4A1E17e339dB38aA5"
# model = "xop3qwen1b7"

def get_test_response():
    """直接返回ai的结果"""
    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是一只小猫。"},
            {"role": "user", "content": "你好？"},
        ],
        max_tokens=1000,
        temperature=1.5,
        stream=False
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    print(get_test_response())


def get_response(message="你好", api_key=api_key, max_tokens=1000, system_message=""):
    """
    发送提示词，返回ai的回复。都是简单字符串。
    非流式输出，需要等待回答全部生成完。
    默认使用deepseek v3 非思考型，有默认 api key。
    """
    r = ""
    for i in get_response_streamed(message, api_key, max_tokens, system_message):
        r += i
    return r


def get_response_streamed(message:str="你好", api_key:str=api_key, max_tokens:int=1000, system_message:str=""):
    """
    发送提示词，返回ai的回复(流式输出）。都是简单字符串。
    默认使用deepseek v3 非思考型，有默认 api key。
    """
    m = []
    if system_message:
        m.append({"role": "system", "content": system_message})

    m.append({"role": "user", "content": str(message)})
    return get_response_streamed_base(m, api_key, max_tokens)


def get_response_streamed_base(message: list, api_key: str = api_key, max_tokens: int = 1000):
    """
    发送提示词，返回ai的回复(流式输出）。发送消息列表。
    默认使用deepseek v3 非思考型，有默认 api key。
    """
    client = OpenAI(api_key=api_key, base_url=base_url)

    response = client.chat.completions.create(
        model=model,
        messages=message,
        max_tokens=max_tokens,
        temperature=0.7,
        stream=True
    )
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            yield content


# 定义一个可供模型调用的外部函数
def select_photos(id: str):
    """
    选择一张图片
    """
    print(f"====图片id:{id}")
    return f"选择了图片{id}。", id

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

def get_photos(messages: list, api_key: str = api_key, max_tokens: int = 1000):
    client = OpenAI(api_key=api_key, base_url=base_url)
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice="auto"
    )
    response_message = response.choices[0].message
    # 检查模型是否要求调用函数
    if response_message.tool_calls:
        called_result = []
        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)
            # 根据函数名，调用我们本地对应的函数
            if function_name == "select_photos":
                function_response, id = select_photos(id=function_args.get("id"))
                called_result.append({"img": str(id), "response": function_response})
        return json.dumps(called_result)
    return json.dumps([{"img": "err", "response": "err"}])