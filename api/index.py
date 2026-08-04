# api/index.py
from flask import Flask, request, jsonify, make_response
import json
import os
import urllib.request

app = Flask(__name__)

# ============================================
# ?? 重要：把下面两行改成你自己的认证信息！
# 在 AliGenie 平台上看到的文件名和内容
AUTH_FILENAME = "2af4196c3c75b39e7adcb9cd181c2dc8.txt"
AUTH_CONTENT = "Jfc4Z4Ur15JwUBuvUQD5wg7Nu8+l+HscqYlfofbyJdbcO0BMKa8ADrPbucWQVDTr"
# ============================================

@app.route('/' + AUTH_FILENAME, methods=['GET'])
def auth_file():
    response = make_response(AUTH_CONTENT)
    response.headers['Content-Type'] = 'text/plain; charset=utf-8'
    return response

@app.route('/', methods=['POST'])
def chat():
    data = request.json or {}
    
    user_query = ""
    for slot in data.get('slotEntities', []):
        if slot.get('parameterName') == 'query':
            user_query = slot.get('standardValue', slot.get('originalValue', ''))
            break
    
    if not user_query:
        user_query = data.get('utterance', '你好')
    
    api_key = os.environ.get('API_KEY', '')
    api_url = os.environ.get('API_URL', 'https://api.siliconflow.cn/v1/chat/completions')
    model = os.environ.get('MODEL', 'deepseek-ai/DeepSeek-V3')
    
    ai_reply = "抱歉，我暂时无法回答。"
    
    if api_key:
        try:
            payload = json.dumps({
                "model": model,
                "messages": [
                    {"role": "system", "content": "你是一个友好的AI助手，回答要简洁口语化，适合语音播报，控制在80字以内。"},
                    {"role": "user", "content": user_query}
                ],
                "max_tokens": 150
            }).encode('utf-8')
            
            req = urllib.request.Request(
                api_url,
                data=payload,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=10) as resp:
                result = json.loads(resp.read().decode('utf-8'))
                ai_reply = result['choices'][0]['message']['content']
        except Exception as e:
            ai_reply = "抱歉，我暂时无法回答，请稍后再试。"
    else:
        ai_reply = "API密钥未配置，请在环境变量中设置API_KEY。"
    
    return jsonify({
        "returnCode": "0",
        "returnErrorSolution": "",
        "returnMessage": "",
        "returnValue": {
            "reply": ai_reply,
            "resultType": "RESULT",
            "executeCode": "SUCCESS"
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9000)