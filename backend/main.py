from flask import Flask, request, Response, send_file
# from flask_cors import CORS
import os
from datetime import datetime

from ai_apis import get_response, get_response_streamed, get_response_streamed_base
import database

app = Flask(__name__)
# CORS(app)

@app.route('/', methods=['GET'])
def handle_get():
    # return """
    # <a href=\"/pages/main\">主页</a><br/>
    # <a href=\"/test_ai\">简单ai回复</a><br/>
    # <a href=\"/test_ai_streamed\">流式ai回复</a><br/>
    # <a href=\"/database\">数据库测试</a><br/>
    # """
    return index_html()

# 页面相关接口 ###################################################

web_prefix = "frontend/"

@app.route('/pages/main', methods=['GET'])
def index_html():
    with open(web_prefix+"/index.html", "r", encoding="utf-8") as f:
        content = f.read()
        return content

@app.route('/pages/<path:filename>', methods=['GET'])
def request_web(filename):
    if not os.path.exists(web_prefix+filename):
        return f"{web_prefix+filename}不存在。", 404
    with open(web_prefix+f"/{filename}", "r", encoding="utf-8") as f:
        content = f.read()
        return content

# AI 相关接口 ###############################################################

# @app.route('/test_ai', methods=['GET'])
# def test_ai():
#     with open("backend/get-the-result.html", "r", encoding="utf-8") as f:
#         content = f.read()
#         return content

# @app.route('/test_ai_streamed', methods=['GET'])
# def test_ai_streamed():
#     with open("backend/流式输出.html", "r", encoding="utf-8") as f:
#         content = f.read()
#         return content

# @app.route('/database', methods=['GET'])
# def test_database():
#     with open("backend/数据库测试.html", "r", encoding="utf-8") as f:
#         content = f.read()
#         return content


# @app.route('/ai', methods=['POST'])
# def request_ai():
#     msg = request.json.get("message")
#     if msg:
#         return get_response(message=msg)
#     return "error"


# 会话列表
# 10个小时清理一次
# { key: msg_list, ... }
msg_list_dict: dict = {}
# { key: 创建的时刻, ... }
msg_list_dict_item_time: dict = {}

# 带有会话记录
@app.route('/ai_streamed_with_session', methods=['POST'])
def request_ai_streamed():
    # 要发的消息
    msg = request.json.get("message")
    # 之前的AI回复
    assistant_response = request.json.get("assistant")
    # 会话ID(未发送ID：None也算，测试用)
    id  = str(request.json.get("id"))
    # print(id)
    # print(msg_list_dict)

    sysmsg = "你是杭州电子科技大学新生答疑助手信灵（信：一指杭电在电子信息领域的领跑地位，二指“信息，消息”。灵：一指智能体的灵性，二指“灵通”与“信”搭配起来就是“消息灵通”），你会和学生聊天、根据已知的知识答疑。"

    # 删除过期会话记录
    for i in list(msg_list_dict_item_time):
        if (datetime.now() - msg_list_dict_item_time[i]).total_seconds() >= 60*60*10: # 10小时
            msg_list_dict_item_time.pop(i)
            msg_list_dict.pop(i)
    # 创建新记录
    if not id in msg_list_dict:
        # 指令和知识库分离，让AI更高理解规则、参考数据和用户需求，产生更准确的回复
        msg_list_dict[id] = [{"role": "system", "content": "知识库:" + known_information()},
                             {"role": "system", "content": sysmsg}]
        # 记录创建时刻
        msg_list_dict_item_time[id] = datetime.now()
    # 添加AI回复，补全记录
    if assistant_response:
        msg_list_dict[id].append({"role": "assistant", "content": assistant_response})
    if msg:
        msg_list_dict[id].append({"role": "system", "content": "当前时间:" + datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
        msg_list_dict[id].append({"role": "system", "content": "你的回答需要简洁且温暖。"})
        msg_list_dict[id].append({"role": "user", "content": msg})
        print(msg_list_dict[id])
        print(msg_list_dict_item_time)
        result = get_response_streamed_base(message=msg_list_dict[id])
        return Response(result)
    return "error"
# @app.route('/ai_streamed', methods=['POST'])
# def request_ai_streamed():
#     msg = request.json.get("message")
#     if msg:
#         sysmsg = "你是杭州电子科技大学新生答疑助手信灵（信：一指杭电在电子信息领域的领跑地位，二指“信息，消息”。灵：一指智能体的灵性，二指“灵通”与“信”搭配起来就是“消息灵通”），会和学生聊天、根据已知的知识答疑。不要使用markdown格式，请使用纯文本格式输出回答，模拟通讯软件聊天。"
#         knowledge =  known_information()
#         # 指令和知识库分离，让AI更高理解规则、参考数据和用户需求，产生更准确的回复
#         msg_list = [{"role": "system", "content": sysmsg},
#                     {"role": "system", "content": "知识库:" + knowledge},
#                     {"role": "user", "content": str(msg)}]
#         return Response(get_response_streamed_base(message=msg_list))
#     return "error"
# def request_ai_streamed():
#     msg = request.json.get("message")
#     if msg:
#         sysmsg = "你是杭州电子科技大学通信工程学院大二通小信学长，会和学生聊天、根据已知的知识答疑。不要使用markdown格式，请使用纯文本格式输出回答。"
#         sysmsg += "你知道：" + known_information()
#         return Response(get_response_streamed(message=msg, system_message=sysmsg))
#     return "error"

# 数据库相关接口 ####################################

@app.route('/save', methods=['POST'])
def save_data():
    key = request.json.get("key")
    value = request.json.get("value")
    if key and value:
        # return database.save(key, value)
        database.save(key, value)
        return "ok"
    else:
        return "error"

@app.route('/read', methods=['POST'])
def read_data():
    key = request.json.get("key")
    if key:
        value = database.read(key)
        return value if value is not None else ""
    return "error"

# 知识库获取接口 ##########################################


# @app.route('/known_information', methods=['GET'])
def known_information():
    with open("知识库.txt", "r", encoding="utf-8") as f:
        content = f.read()
        return content

@app.route('/头像.png', methods=['GET'])
def get_head_img():
    with open("头像.png", "rb") as f:
        content = f.read()
        return content

@app.route('/img/<path:img_file_name>', methods=['GET'])
def get_school_image(img_file_name):
    # with open(img_file_name, "rb") as f:
    #     content = f.read()
    #     return content
    return send_file("../" + img_file_name)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000, debug=True)
