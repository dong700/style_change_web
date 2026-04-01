"""文章改写工具"""

import json
from typing import Dict, Any
from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context


def get_text_content(content):
    """安全地提取文本内容"""
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        if content and isinstance(content[0], str):
            return " ".join(content)
        else:
            return " ".join(item.get("text", "") for item in content if isinstance(item, dict) and item.get("type") == "text")
    return str(content)


def _rewrite_article_impl(
    target_text: str,
    style_labels: str,
    style_words: str,
    quantitative_features: str
) -> str:
    """将目标文章改写成示例风格的实现"""
    try:
        if not target_text or not target_text.strip():
            return "错误：目标文章内容为空"
        
        # 构建 LLM 客户端
        client = LLMClient()
        
        # 构建系统提示词
        system_prompt = """你是一位专业的文本改写专家。

【改写要求】
1. 忠于原意：保持核心事实、数据、观点不变
2. 风格转换：全面应用风格标签指导
3. 自然流畅：文本自然、连贯、可读
4. 长度相当：改写后长度与原文相当（±20%）

【应用策略】
1. 应用风格标签（最重要）：逐条应用 15-20 个标签
2. 参考量化特征（重要）：
   - 平均句长 → 调整句子长度
   - 词汇丰富度 → 控制词汇多样性
   - Flesch-Kincaid 等级 → 调整文本难度
3. 应用风格词频：自然融入目标词汇

【输出】
直接输出改写后的完整文章，不要任何说明文字。"""
        
        # 构建用户提示词
        user_prompt = f"""请将以下文章改写成指定的风格。

【目标文章】
{target_text[:3000]}{'...' if len(target_text) > 3000 else ''}

【风格标签】
{style_labels}

【风格词频】
{style_words}

【量化特征】
{quantitative_features}

请严格应用以上风格特征，改写目标文章。直接输出改写后的文章，不要任何说明文字。"""
        
        # 调用 LLM
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = client.invoke(
            messages=messages,
            model="doubao-seed-2-0-pro-260215",
            temperature=0.7,
            max_completion_tokens=16000
        )
        
        # 提取响应内容
        rewritten_text = get_text_content(response.content)
        
        return rewritten_text
        
    except Exception as e:
        return f"文章改写失败：{str(e)}"


@tool
def rewrite_article(
    target_text: str,
    style_labels: str,
    style_words: str,
    quantitative_features: str
) -> str:
    """
    将目标文章改写成示例风格。
    
    Args:
        target_text: 待改写的目标文章
        style_labels: 风格标签（JSON 字符串，包含 15-20 个标签）
        style_words: 风格词频（JSON 字符串，10-20 个词）
        quantitative_features: 可量化特征（JSON 字符串）
    
    Returns:
        改写后的文章
    """
    ctx = request_context.get() or new_context(method="rewrite_article")
    return _rewrite_article_impl(target_text, style_labels, style_words, quantitative_features)


@tool
def save_style_analysis(
    file_name: str,
    basic_info: str,
    syntactic_features: str,
    lexical_features: str,
    readability_features: str,
    structural_features: str,
    llm_analysis: str,
    word_frequency: str
) -> str:
    """
    保存风格分析结果为 JSON 文件。
    
    Args:
        file_name: 原始文件名
        basic_info: 基本信息（JSON 字符串）
        syntactic_features: 句法特征（JSON 字符串）
        lexical_features: 词汇特征（JSON 字符串）
        readability_features: 可读性特征（JSON 字符串）
        structural_features: 结构特征（JSON 字符串）
        llm_analysis: LLM 风格分析（JSON 字符串）
        word_frequency: 词频统计（JSON 字符串）
    
    Returns:
        保存的 JSON 文件路径
    """
    ctx = request_context.get() or new_context(method="save_style_analysis")
    
    try:
        import os
        import tempfile
        
        # 解析 JSON 字符串
        basic = json.loads(basic_info) if basic_info else {}
        syntactic = json.loads(syntactic_features) if syntactic_features else {}
        lexical = json.loads(lexical_features) if lexical_features else {}
        readability = json.loads(readability_features) if readability_features else {}
        structural = json.loads(structural_features) if structural_features else {}
        llm = json.loads(llm_analysis) if llm_analysis else {}
        word_freq = json.loads(word_frequency) if word_frequency else {}
        
        # 组合结果
        result = {
            "基本信息": basic,
            "句法特征": syntactic,
            "词汇特征": lexical,
            "可读性特征": readability,
            "结构特征": structural,
            "LLM 风格分析": llm,
            "词频统计": word_freq
        }
        
        # 生成文件名
        base_name = os.path.splitext(file_name)[0]
        output_file = f"/tmp/{base_name}_style.json"
        
        # 保存到临时文件
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        return f"风格分析结果已保存至：{output_file}"
        
    except Exception as e:
        return f"保存风格分析结果失败：{str(e)}"
