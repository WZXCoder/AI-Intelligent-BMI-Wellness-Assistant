# AI 智能 BMI 健康助手

一款基于 AI 的健康分析工具，支持 BMI 计算、基础代谢率分析以及 AI 驱动的个性化健康建议。

## 功能特性

- **BMI 计算** - 输入身高体重，实时计算身体质量指数
- **智能分级** - 自动判定体重等级（偏瘦/正常/超重/肥胖）
- **代谢分析** - 计算基础代谢率 (BMR) 和每日所需热量 (TDEE)
- **AI 健康建议** - 基于本地 Ollama 大模型，生成个性化饮食与运动方案
- **美观界面** - 响应式设计，紫蓝渐变主题

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18.2.0, axios, CSS3 |
| 后端 | Flask 2.3.3, Flask-CORS |
| AI | Ollama (deepseek-r1:7b) |

## 项目结构

```
BMI计算/
├── backend/
│   ├── app.py              # Flask API 服务
│   └── requirements.txt    # Python 依赖
└── frontend/
    ├── public/
    │   └── index.html      # HTML 入口
    ├── src/
    │   ├── App.js          # React 主组件
    │   ├── index.css       # 样式文件
    │   └── index.js        # React 入口
    └── package.json        # 前端依赖
```

## 快速开始

### 环境要求

- Node.js 16+
- Python 3.8+
- Ollama (已部署 deepseek-r1:7b 模型)

### 1. 启动后端服务

```bash
cd backend
pip install -r requirements.txt
python app.py
```

后端服务将运行在 `http://localhost:5000`

### 2. 启动前端服务

```bash
cd frontend
npm install
npm start
```

前端应用将运行在 `http://localhost:3000`

### 3. 确保 Ollama 运行

```bash
ollama run deepseek-r1:7b
```

## API 接口

### BMI 计算与 AI 分析

```
POST /api/bmi
Content-Type: application/json

{
  "height": 175,
  "weight": 70,
  "gender": "男",
  "age": 25
}
```

**响应示例：**

```json
{
  "bmi": 22.86,
  "level": "正常",
  "advice": "您的体重处于正常范围...",
  "gender": "男",
  "age": 25,
  "bmr": 1661.2,
  "tdee": 1993.4
}
```

### AI 健康建议

```
POST /api/advice
Content-Type: application/json

{
  "prompt": "请给我一些健康饮食建议"
}
```

## BMI 参考范围

| 范围 | 等级 |
|------|------|
| < 18.5 | 偏瘦 |
| 18.5 - 24 | 正常 |
| 24 - 28 | 超重 |
| 28 - 30 | 轻度肥胖 |
| 30 - 35 | 中度肥胖 |
| ≥ 35 | 重度肥胖 |

## 计算公式

**BMI**

$$
BMI = \frac{体重(kg)}{身高(m)^2}
$$

**BMR (Mifflin-St Jeor 方程)**

- 男性：
$$BMR = 10 \times weight + 6.25 \times height - 5 \times age + 5$$
- 女性：
$$BMR = 10 \times weight + 6.25 \times height - 5 \times age - 161$$

**TDEE**

$$
TDEE = BMR \times 1.2
$$

