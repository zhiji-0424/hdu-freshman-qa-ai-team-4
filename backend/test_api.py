# Please install OpenAI SDK first: `pip3 install openai`

from openai import OpenAI

def get_response():
    """直接返回ai的结果"""
    client = OpenAI(api_key="sk-c60408d989f34dd9848a56c6331831b9", base_url="https://api.deepseek.com")

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是一个杯子。"},
            {"role": "user", "content": "你好？"},
        ],
        max_tokens=1000,
        temperature=1.5,
        stream=False
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    print(get_response())