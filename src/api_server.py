"""文章风格分析与改写系统 - API 服务"""

import os
import json
import tempfile
import shutil
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 导入工具
from src.tools.docx_processor import _extract_text_from_docx_impl, _get_docx_info_impl
from src.tools.style_analyzer import _analyze_style_features_impl, _get_word_frequency_impl
from src.tools.llm_style_analyzer import _generate_style_labels_impl, _filter_style_words_impl
from src.tools.article_rewriter import _rewrite_article_impl

app = FastAPI(title="文章风格分析与改写系统")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 临时文件存储目录
UPLOAD_DIR = Path(tempfile.gettempdir()) / "style_analysis_uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


class AnalyzeRequest(BaseModel):
    """分析请求"""
    file_path: str


class RewriteRequest(BaseModel):
    """改写请求"""
    target_text: str
    style_labels: str
    style_words: str
    quantitative_features: str


@app.get("/")
async def root():
    """返回前端页面"""
    return FileResponse(Path(__file__).parent.parent / "assets" / "index.html")


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传 Word 文档"""
    try:
        # 验证文件类型
        if not file.filename.endswith('.docx'):
            raise HTTPException(status_code=400, detail="仅支持 .docx 格式的文件")
        
        # 验证文件大小
        content = await file.read()
        if len(content) > 16 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="文件大小不能超过 16MB")
        
        # 保存文件
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, 'wb') as f:
            f.write(content)
        
        return {"file_path": str(file_path), "filename": file.filename}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze")
async def analyze_document(request: AnalyzeRequest):
    """分析文档风格"""
    try:
        # 提取文本
        text = _extract_text_from_docx_impl(request.file_path)
        if text.startswith("错误"):
            raise HTTPException(status_code=400, detail=text)
        
        # 分析可量化特征
        features_json = _analyze_style_features_impl(text)
        features = json.loads(features_json)
        
        # 统计词频
        word_freq_json = _get_word_frequency_impl(text)
        word_freq = json.loads(word_freq_json)
        
        # 生成风格标签
        labels_json = _generate_style_labels_impl(text, features_json)
        labels = json.loads(labels_json)
        
        # 过滤风格词
        style_words_json = _filter_style_words_impl(word_freq_json)
        style_words = json.loads(style_words_json)
        
        # 组合结果
        result = {
            "基本信息": features.get("基本信息", {}),
            "句法特征": features.get("句法特征", {}),
            "词汇特征": features.get("词汇特征", {}),
            "可读性特征": features.get("可读性特征", {}),
            "结构特征": features.get("结构特征", {}),
            "LLM 风格分析": labels,
            "词频统计": style_words
        }
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rewrite")
async def rewrite_article_api(request: RewriteRequest):
    """改写文章"""
    try:
        # 调用改写工具
        rewritten_text = _rewrite_article_impl(
            request.target_text,
            request.style_labels,
            request.style_words,
            request.quantitative_features
        )
        
        if rewritten_text.startswith("错误") or rewritten_text.startswith("文章改写失败"):
            raise HTTPException(status_code=400, detail=rewritten_text)
        
        return {"rewritten_text": rewritten_text}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "ok"}


# 挂载静态文件
assets_path = Path(__file__).parent.parent / "assets"
if assets_path.exists():
    app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
