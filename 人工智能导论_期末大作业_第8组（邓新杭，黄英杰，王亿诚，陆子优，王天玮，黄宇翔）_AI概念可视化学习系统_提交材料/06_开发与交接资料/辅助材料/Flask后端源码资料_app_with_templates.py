import os
from flask import Flask, request, jsonify
from openai import OpenAI

app = Flask(__name__)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

# 定义不同知识点的Prompt模板
TEMPLATES = {
    "knn": """请解释KNN算法，并严格按照JSON格式输出...""",  # 这里粘贴完整模板
    "neural_network": """请解释神经网络，并严格按照JSON格式输出...""",
    "cnn": """请解释CNN，并严格按照JSON格式输出...""",
}

@app.route('/ask', methods=['POST'])
def ask_model():
    data = request.get_json()
    user_question = data.get('question', '')
    
    # 根据用户问题判断用哪个模板（简单示例）
    if "KNN" in user_question or "knn" in user_question:
        content = TEMPLATES["knn"]
    elif "神经网络" in user_question or "Neural" in user_question:
        content = TEMPLATES["neural_network"]
    elif "CNN" in user_question or "卷积" in user_question:
        content = TEMPLATES["cnn"]
    else:
        # 默认直接用用户的问题
        content = user_question
    
    messages = [{"role": "user", "content": content}]
    
    completion = client.chat.completions.create(
        model="qwen-plus",
        messages=messages,
        temperature=0.8,
    )
    
    return jsonify({"answer": completion.choices[0].message.content})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)