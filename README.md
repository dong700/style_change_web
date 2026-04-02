# 文章风格分析与改写系统

## 项目概述
这是一个智能文章风格分析与改写系统，能够分析 Word 文档的写作风格，生成详细的风格标签，并将目标文章改写成指定风格。

## 核心功能

### 1. 风格分析
- 从 Word 文档提取文本
- 分析可量化风格特征（句法、词汇、可读性、结构）
- 生成 15-20 个详细的风格标签
- 每个标签包含名称、强度评分（1-5星）和改写指导

### 2. 风格标签编辑
- 查看、编辑、添加、删除风格标签
- 实时更新分析结果

### 3. 文章改写
- 根据风格标签改写目标文章
- 保持原意的同时转换风格
- 支持文本输入和文件上传

## 快速开始

### 方式一：使用前端界面（推荐）

1. **启动 API 服务器**
```bash
cd /workspace/projects
uv run uvicorn src.api_server:app --host 0.0.0.0 --port 8000
```

2. **访问前端页面**
打开浏览器访问：http://localhost:8000

3. **使用步骤**
   - 上传 Word 文档（.docx 格式）
   - 点击"开始风格分析"
   - 查看分析结果，编辑风格标签
   - 点击"开始改写"进行文章改写

### 方式二：使用 Agent API

## 本地运行
### 运行流程
bash scripts/local_run.sh -m flow

### 运行节点
bash scripts/local_run.sh -m node -n node_name

# 启动HTTP服务
bash scripts/http_run.sh -m http -p 5000

## API 接口

### 1. 上传文件
```
POST /api/upload
Content-Type: multipart/form-data

参数：
- file: Word 文档文件（.docx）

返回：
{
  "file_path": "文件保存路径",
  "filename": "文件名"
}
```

### 2. 分析文档
```
POST /api/analyze
Content-Type: application/json

参数：
{
  "file_path": "文件路径"
}

返回：
{
  "基本信息": {...},
  "句法特征": {...},
  "词汇特征": {...},
  "可读性特征": {...},
  "结构特征": {...},
  "LLM 风格分析": {
    "overall_style_summary": "整体风格概述",
    "style_labels": [...],
    "rewrite_suggestions": [...]
  },
  "词频统计": {...}
}
```

### 3. 改写文章
```
POST /api/rewrite
Content-Type: application/json

参数：
{
  "target_text": "目标文章",
  "style_labels": "风格标签JSON",
  "style_words": "风格词频JSON",
  "quantitative_features": "量化特征JSON"
}

返回：
{
  "rewritten_text": "改写后的文章"
}
```

## 测试

项目已包含测试文档，可用于测试完整流程：
- 测试文档路径：`assets/test_document.docx`

## 技术栈

- **后端框架**: FastAPI
- **前端**: HTML + CSS + JavaScript + Tailwind CSS
- **LLM**: doubao-seed-2-0-pro-260215
- **文档处理**: python-docx
- **Agent 框架**: LangChain + LangGraph

