# 神机妙算 · AI 八字命理推演

本地运行的 AI 八字命理推演工具，输入生辰信息，自动计算四柱八字并由 AI 生成专业命理分析。

**无需注册 · 无数据留存 · 完全免费 · 隐私安全**

## 技术栈

- **八字计算**: 纯 Python 实现，天干地支/五行/十神/藏干/纳音
- **AI 解读**: Ollama 本地大模型 (qwen3:8b)
- **界面**: 纯 HTML/CSS/JS，单文件服务器

## 快速开始

```bash
# 安装依赖
pip install lunardate

# 确保 Ollama 已安装并运行
ollama pull qwen3:8b

# 启动服务
cd shenji
python3 server.py
```

浏览器打开 http://localhost:8765

## 命令行使用

```bash
# 仅计算八字
python3 bazi_engine.py

# AI 解读
python3 analyze.py 1990-01-01 12:00 男
```

## 项目结构

```
shenji/
├── server.py        # Web 服务 + 界面
├── bazi_engine.py   # 八字计算引擎
├── analyze.py       # AI 解读模块
└── README.md
```

## 功能

- 四柱八字精确计算（年/月/日/时）
- 天干地支/五行分析
- 十神/藏干/纳音
- AI 命理解读（日主强弱/格局/性格/事业/财运/婚姻/健康）

## License

MIT
