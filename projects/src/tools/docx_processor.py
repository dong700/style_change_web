"""Word 文档处理工具"""

import os
import tempfile
from typing import Dict, Any
from langchain.tools import tool
from docx import Document
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context


def _extract_text_from_docx_impl(file_path: str) -> str:
    """从 Word 文档中提取纯文本内容的实现"""
    try:
        # 验证文件扩展名
        if not file_path.lower().endswith('.docx'):
            return "错误：仅支持 .docx 格式的文件"
        
        # 验证文件是否存在
        if not os.path.exists(file_path):
            return f"错误：文件不存在：{file_path}"
        
        # 验证文件大小（16MB限制）
        file_size = os.path.getsize(file_path)
        if file_size > 16 * 1024 * 1024:
            return f"错误：文件大小超过16MB限制（当前大小：{file_size / 1024 / 1024:.2f}MB）"
        
        # 读取文档
        doc = Document(file_path)
        
        # 提取文本内容
        paragraphs = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:  # 跳过空段落
                paragraphs.append(text)
        
        # 合并文本，保留段落结构
        full_text = '\n\n'.join(paragraphs)
        
        return full_text
        
    except Exception as e:
        return f"提取文本失败：{str(e)}"


@tool
def extract_text_from_docx(file_path: str) -> str:
    """
    从 Word 文档中提取纯文本内容。
    
    Args:
        file_path: Word 文档的文件路径（.docx 格式）
    
    Returns:
        提取的纯文本内容，保留段落结构
    """
    ctx = request_context.get() or new_context(method="extract_text_from_docx")
    return _extract_text_from_docx_impl(file_path)


def _get_docx_info_impl(file_path: str) -> str:
    """获取 Word 文档基本信息的实现"""
    try:
        # 验证文件
        if not os.path.exists(file_path):
            return f"错误：文件不存在：{file_path}"
        
        if not file_path.lower().endswith('.docx'):
            return "错误：仅支持 .docx 格式"
        
        # 获取文件信息
        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        
        # 读取文档
        doc = Document(file_path)
        
        # 统计信息
        paragraph_count = len(doc.paragraphs)
        word_count = sum(len(para.text.split()) for para in doc.paragraphs)
        char_count = sum(len(para.text) for para in doc.paragraphs)
        
        info = {
            "文件名": file_name,
            "文件大小": f"{file_size / 1024:.2f} KB",
            "段落数": paragraph_count,
            "词数": word_count,
            "字符数": char_count
        }
        
        return str(info)
        
    except Exception as e:
        return f"获取文档信息失败：{str(e)}"


@tool
def get_docx_info(file_path: str) -> str:
    """
    获取 Word 文档的基本信息。
    
    Args:
        file_path: Word 文档的文件路径
    
    Returns:
        文档基本信息（文件名、大小、段落数等）
    """
    ctx = request_context.get() or new_context(method="get_docx_info")
    return _get_docx_info_impl(file_path)

