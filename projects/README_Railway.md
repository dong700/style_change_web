# 文章风格分析与改写系统

一个智能文本风格分析和改写工具，支持 Word 文档上传、风格特征提取、风格标签生成和文章改写。

## 🚀 快速部署到 Railway

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/template/xxx)

### 部署步骤

1. **Fork 本仓库** 到你的 GitHub

2. **访问 Railway**：https://railway.app

3. **创建项目**：
   - 点击 "New Project"
   - 选择 "Deploy from GitHub repo"
   - 选择你 fork 的仓库

4. **等待部署**：2-3 分钟

5. **获取域名**：部署成功后自动生成域名

## 📖 使用方法

### Web 界面
访问部署后的域名，上传 Word 文档或粘贴文本即可使用。

### API 文档
访问 `https://你的域名/docs` 查看 Swagger API 文档。

## 🛠️ 本地开发

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
python -m uvicorn src.api_server:app --reload

# 访问
open http://localhost:8000
```

## 📁 项目结构

```
.
├── src/
│   ├── api_server.py      # API 服务
│   ├── agents/            # Agent 代码
│   └── tools/             # 工具函数
├── assets/
│   ├── index.html         # Web 界面
│   └── demo_standalone.html # 独立演示版
├── Procfile               # Railway 启动命令
├── runtime.txt            # Python 版本
└── requirements.txt       # 依赖列表
```

## ✨ 功能特性

- ✅ Word 文档上传和文本提取
- ✅ 可量化风格特征分析
- ✅ LLM 深度风格标签生成（15-20个）
- ✅ 风格标签编辑和管理
- ✅ 基于风格的文章改写
- ✅ 优雅的 Web 界面

## 📄 License

MIT License
