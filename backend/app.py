from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import re

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 清理 Markdown 标记
def clean_markdown(text):
    # 移除标题标记
    text = re.sub(r'^#+\s', '', text, flags=re.MULTILINE)
    # 移除粗体和斜体标记
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
    text = re.sub(r'\*([^*]+)\*', r'\1', text)
    text = re.sub(r'__([^_]+)__', r'\1', text)
    text = re.sub(r'_([^_]+)_', r'\1', text)
    # 移除链接标记
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    # 移除代码块标记
    text = re.sub(r'```[\s\S]*?```', '', text)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    # 移除列表标记
    text = re.sub(r'^(\s*[-*+]|\s*\d+\.)\s', '', text, flags=re.MULTILINE)
    # 移除分隔线
    text = re.sub(r'^\s*[-*_]{3,}\s*$', '', text, flags=re.MULTILINE)
    # 移除多余的空行
    text = re.sub(r'\n{3,}', '\n\n', text)
    # 移除首尾空白
    text = text.strip()
    return text

# BMI 等级判定
def get_bmi_level(bmi):
    if bmi < 18.5:
        return "偏瘦"
    elif 18.5 <= bmi < 24:
        return "正常"
    elif 24 <= bmi < 28:
        return "超重"
    elif 28 <= bmi < 30:
        return "轻度肥胖"
    elif 30 <= bmi < 35:
        return "中度肥胖"
    else:
        return "重度肥胖"

# 计算 BMI
def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 2)

# 计算基础代谢率 (BMR) - 使用 Mifflin-St Jeor 方程
def calculate_bmr(weight, height_cm, age, gender):
    if gender == '男':
        bmr = 10 * weight + 6.25 * height_cm - 5 * age + 5
    elif gender == '女':
        bmr = 10 * weight + 6.25 * height_cm - 5 * age - 161
    else:
        bmr = 10 * weight + 6.25 * height_cm - 5 * age - 78
    return round(bmr, 1)

# 计算每日所需热量 (TDEE) - 久坐不动
def calculate_tdee(bmr):
    return round(bmr * 1.2, 1)

# 调用本地 Ollama 模型
def call_ollama(bmi, level, gender=None, age=None, bmr=None, tdee=None):
    bmi_info = f"""
用户信息：
- BMI 数值：{bmi}
- 体重等级：{level}
- 性别：{gender if gender else '未提供'}
- 年龄：{age if age else '未提供'}"""

    if bmr and tdee:
        bmi_info += f"""
- 基础代谢率 (BMR)：{bmr} 千卡/天
- 每日所需热量 (TDEE)：{tdee} 千卡/天"""

    prompt = f"""请根据以下信息提供专业的健康分析和建议：

{bmi_info}

请提供以下几个方面的建议：
1. 当前体重状况解读
2. 饮食调整建议（包括根据BMR和TDEE给出具体的每日热量摄入建议）
3. 运动方案建议
4. 健康注意事项

请用简洁、专业、实用的语言回答。
"""
    
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "deepseek-r1:7b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            advice = result.get("response", "未获取到 AI 分析结果")
            return clean_markdown(advice)
        else:
            return f"模型调用失败，状态码: {response.status_code}"
    except Exception as e:
        return f"调用本地模型失败: {str(e)}"

# BMI 计算与 AI 分析接口
@app.route('/api/bmi', methods=['POST'])
def bmi_analysis():
    try:
        data = request.json
        weight = float(data.get('weight'))
        height = float(data.get('height'))

        if weight <= 0 or height <= 0:
            return jsonify({"error": "身高和体重必须大于0"}), 400

        # 计算 BMI
        bmi = calculate_bmi(weight, height)
        level = get_bmi_level(bmi)

        # 获取可选参数
        gender = data.get('gender')
        age = data.get('age')

        # 计算 BMR 和 TDEE（仅当提供了性别和年龄时）
        bmr = None
        tdee = None
        if gender and age:
            bmr = calculate_bmr(weight, height, age, gender)
            tdee = calculate_tdee(bmr)

        # 调用 AI 分析
        ai_advice = call_ollama(bmi, level, gender, age, bmr, tdee)

        return jsonify({
            "bmi": bmi,
            "level": level,
            "advice": ai_advice,
            "gender": gender,
            "age": age,
            "bmr": bmr,
            "tdee": tdee
        })
    except ValueError:
        return jsonify({"error": "请输入有效的数字"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 健康建议接口（单独调用 AI）
@app.route('/api/advice', methods=['POST'])
def advice():
    try:
        data = request.json
        prompt = data.get('prompt', '')
        
        if not prompt:
            return jsonify({"error": "请提供问题"}), 400
        
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "deepseek-r1:7b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            return jsonify({"advice": result.get("response", "")})
        else:
            return jsonify({"error": f"模型调用失败"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
