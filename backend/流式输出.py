from flask import Flask, request, Response
from flask_cors import CORS

from ai_apis import get_response_streamed, get_response
import summarize_article


app = Flask(__name__)
CORS(app)


@app.route('/ai', methods=['POST'])
def request_ai():
    msg = request.json.get("message")
    if msg:
        return Response(get_response_streamed(message=msg))
    return "error: " + get_response("")


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)