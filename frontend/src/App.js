import { useState } from 'react';
import axios from 'axios';
import './index.css';

function App() {
  const [height, setHeight] = useState('');
  const [weight, setWeight] = useState('');
  const [gender, setGender] = useState('');
  const [age, setAge] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const getLevelClass = (level) => {
    const classMap = {
      '偏瘦': 'level-underweight',
      '正常': 'level-normal',
      '超重': 'level-overweight',
      '轻度肥胖': 'level-obese-light',
      '中度肥胖': 'level-obese-moderate',
      '重度肥胖': 'level-obese-severe'
    };
    return classMap[level] || 'level-normal';
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setResult(null);

    if (!height || !weight) {
      setError('请输入身高和体重');
      return;
    }

    const heightNum = parseFloat(height);
    const weightNum = parseFloat(weight);

    if (isNaN(heightNum) || isNaN(weightNum)) {
      setError('请输入有效的数字');
      return;
    }

    if (heightNum <= 0 || weightNum <= 0) {
      setError('身高和体重必须大于0');
      return;
    }

    setLoading(true);

    try {
      const response = await axios.post('http://localhost:5000/api/bmi', {
        height: heightNum,
        weight: weightNum,
        gender: gender || null,
        age: age ? parseInt(age) : null
      });

      setResult(response.data);
    } catch (err) {
      console.error('Error:', err);
      setError(err.response?.data?.error || '服务器连接失败，请确保后端服务已启动');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <div className="header">
        <h1>🏥 BMI 健康计算器</h1>
        <p>输入您的身体数据，获取专业的 AI 健康分析建议</p>
      </div>

      <div className="card">
        <form onSubmit={handleSubmit}>
          <div className="form-row">
            <div className="form-group">
              <label>身高 (cm)</label>
              <input
                type="number"
                value={height}
                onChange={(e) => setHeight(e.target.value)}
                placeholder="请输入身高"
                step="0.1"
                min="0"
              />
            </div>
            <div className="form-group">
              <label>体重 (kg)</label>
              <input
                type="number"
                value={weight}
                onChange={(e) => setWeight(e.target.value)}
                placeholder="请输入体重"
                step="0.1"
                min="0"
              />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>性别（可选）</label>
              <select value={gender} onChange={(e) => setGender(e.target.value)}>
                <option value="">请选择</option>
                <option value="男">男</option>
                <option value="女">女</option>
              </select>
            </div>
            <div className="form-group">
              <label>年龄（可选）</label>
              <input
                type="number"
                value={age}
                onChange={(e) => setAge(e.target.value)}
                placeholder="请输入年龄"
                min="0"
                max="120"
              />
            </div>
          </div>

          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? '计算中...' : '计算 BMI 并获取 AI 建议'}
          </button>
        </form>

        {error && <div className="error-message">⚠️ {error}</div>}

        <div className="bmi-scale">
          <div className="bmi-scale-title">BMI 参考范围</div>
          <div className="bmi-scale-bar">
            <div className="scale-segment segment-underweight">&lt;18.5</div>
            <div className="scale-segment segment-normal">18.5-24</div>
            <div className="scale-segment segment-overweight">24-28</div>
            <div className="scale-segment segment-obese">≥28</div>
          </div>
        </div>
      </div>

      {loading && (
        <div className="result-card">
          <div className="loading">
            <div className="spinner"></div>
            <span style={{ marginLeft: '16px', fontSize: '18px', color: '#667eea' }}>AI 正在分析中...</span>
          </div>
        </div>
      )}

      {result && !loading && (
        <div className="result-card">
          <div className="result-header">
            <div className="bmi-value">{result.bmi}</div>
            <div className={`bmi-level ${getLevelClass(result.level)}`}>
              {result.level}
            </div>
            {result.gender && (
              <p style={{ marginTop: '12px', color: '#666', fontSize: '14px' }}>
                性别：{result.gender}
              </p>
            )}
            {result.age && (
              <p style={{ color: '#666', fontSize: '14px' }}>
                年龄：{result.age} 岁
              </p>
            )}
          </div>

          {result.bmr && (
            <div className="metabolism-info">
              <div className="metabolism-item">
                <div className="metabolism-label">基础代谢率 (BMR)</div>
                <div className="metabolism-value">{result.bmr} <span>千卡/天</span></div>
                <div className="metabolism-desc">安静状态下身体所需最低热量</div>
              </div>
              <div className="metabolism-item">
                <div className="metabolism-label">每日所需热量 (TDEE)</div>
                <div className="metabolism-value">{result.tdee} <span>千卡/天</span></div>
                <div className="metabolism-desc">久坐不动人群的日常消耗</div>
              </div>
            </div>
          )}

          <div className="advice-section">
            <div className="advice-title">AI 健康分析建议</div>
            <div className="advice-content">{result.advice}</div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
