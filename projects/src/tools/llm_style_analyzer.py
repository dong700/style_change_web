"""LLM 风格分析工具 - 生成风格标签"""

import json
from typing import Dict, Any, List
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


def _generate_style_labels_impl(text: str, quantitative_features: str) -> str:
    """使用 LLM 生成文本的风格标签的实现"""
    try:
        if not text or not text.strip():
            return json.dumps({"error": "文本内容为空"}, ensure_ascii=False, indent=2)
        
        # 构建 LLM 客户端
        client = LLMClient()
        
        # 构建系统提示词
        system_prompt = """你是一位资深的文体分析专家和文学批评家，具备敏锐的文本洞察力和深厚的理论素养。

【分析框架】
从以下 5 个维度生成 15-20 个风格标签（每个维度至少 2-3 个）：
1. 叙事逻辑：如"线性编年体"、"因果闭环"、"全知视角"
2. 语言特征：如"半文半白"、"长句主导"、"庄重语体"
3. 修辞策略：如"典故化修辞"、"辩证评价"、"多源互文"
4. 文体功能：如"数据权威"、"三重认证"、"价值引导"
5. 结构形式：如"三级标题"、"疏密有致"、"图文穿插"

【输出格式】
严格的 JSON 格式，包含：
- overall_style_summary: 150-250 字整体概述
- style_labels: 15-20 个标签数组，每个标签包含：
  - label: 标签名称（2-8字）
  - score: 强度评分（1-5星）
  - guidance: 改写指导（100字左右的具体建议）
- rewrite_suggestions: 3-5 条建议数组

注意：
1. 必须生成 15-20 个标签
2. 每个标签都要有具体的改写指导
3. 输出必须是有效的 JSON 格式
4. 不要输出任何额外的说明文字"""
        
        # 构建用户提示词
        user_prompt = f"""请分析以下文本的风格特征。

【文本内容】
{text[:2000]}{'...' if len(text) > 2000 else ''}

【可量化特征】
{quantitative_features}

请生成 15-20 个详细的风格标签，包含标签名称、强度评分（1-5星）和具体的改写指导。"""
        
        # 调用 LLM
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = client.invoke(
            messages=messages,
            model="doubao-seed-2-0-pro-260215",  # 使用旗舰模型
            temperature=0.7,
            max_completion_tokens=8000
        )
        
        # 提取响应内容
        response_text = get_text_content(response.content)
        
        # 尝试解析 JSON
        try:
            # 查找 JSON 开始和结束位置
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                result = json.loads(json_str)
                
                # 验证必需字段
                if "overall_style_summary" not in result:
                    result["overall_style_summary"] = "风格概述生成中..."
                if "style_labels" not in result:
                    result["style_labels"] = []
                if "rewrite_suggestions" not in result:
                    result["rewrite_suggestions"] = []
                
                return json.dumps(result, ensure_ascii=False, indent=2)
            else:
                return json.dumps({"error": "LLM 未返回有效的 JSON 格式", "raw_response": response_text}, ensure_ascii=False, indent=2)
                
        except json.JSONDecodeError as e:
            return json.dumps({"error": f"JSON 解析失败：{str(e)}", "raw_response": response_text}, ensure_ascii=False, indent=2)
        
    except Exception as e:
        return json.dumps({"error": f"LLM 风格分析失败：{str(e)}"}, ensure_ascii=False, indent=2)


@tool
def generate_style_labels(text: str, quantitative_features: str) -> str:
    """
    使用 LLM 生成文本的风格标签。
    
    Args:
        text: 待分析的文本内容
        quantitative_features: 可量化的风格特征（JSON 字符串）
    
    Returns:
        JSON 格式的风格标签分析结果，包含整体风格概述、15-20个风格标签、改写建议
    """
    ctx = request_context.get() or new_context(method="generate_style_labels")
    return _generate_style_labels_impl(text, quantitative_features)


def _filter_style_words_impl(word_frequency: str) -> str:
    """过滤词频统计结果，只保留风格词的实现"""
    try:
        if not word_frequency or not word_frequency.strip():
            return json.dumps({"error": "词频数据为空"}, ensure_ascii=False, indent=2)
        
        # 构建 LLM 客户端
        client = LLMClient()
        
        # 构建提示词
        system_prompt = """你是一个专业的文本风格分析助手。

【重要要求】
1. 必须删除所有与具体内容相关的词（如"办学"、"教育"、"学校"等主题词）
2. 只保留能体现写作风格的"功能词"和"修辞词"
3. 输出结果应该适用于任何文本的风格改写指导
4. 至少保留 10-20 个风格词

【输出格式】
JSON 字典：{"词汇": 次数, ...}

注意：
1. 只输出 JSON，不要其他说明文字
2. 确保输出是有效的 JSON 格式"""
        
        user_prompt = f"""请过滤以下词频统计，只保留风格词：

{word_frequency}

请删除所有主题相关的词，只保留功能词和修辞词。"""
        
        # 调用 LLM
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = client.invoke(
            messages=messages,
            model="doubao-seed-2-0-pro-260215",
            temperature=0.3,
            max_completion_tokens=4000
        )
        
        # 提取响应内容
        response_text = get_text_content(response.content)
        
        # 尝试解析 JSON
        try:
            # 查找 JSON 开始和结束位置
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                result = json.loads(json_str)
                return json.dumps(result, ensure_ascii=False, indent=2)
            else:
                return json.dumps({"error": "LLM 未返回有效的 JSON 格式", "raw_response": response_text}, ensure_ascii=False, indent=2)
                
        except json.JSONDecodeError as e:
            return json.dumps({"error": f"JSON 解析失败：{str(e)}", "raw_response": response_text}, ensure_ascii=False, indent=2)
        
    except Exception as e:
        return json.dumps({"error": f"风格词过滤失败：{str(e)}"}, ensure_ascii=False, indent=2)


@tool
def filter_style_words(word_frequency: str) -> str:
    """
    过滤词频统计结果，只保留风格词（功能词和修辞词）。
    
    Args:
        word_frequency: 词频统计结果（JSON 字符串）
    
    Returns:
        JSON 格式的风格词频统计（10-20个词）
    """
    ctx = request_context.get() or new_context(method="filter_style_words")
    return _filter_style_words_impl(word_frequency)
