"""风格分析工具 - 提取可量化特征"""

import re
import json
import statistics
from typing import Dict, Any, List
from langchain.tools import tool
from collections import Counter
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context


def split_sentences(text: str) -> List[str]:
    """分割文本为句子"""
    # 中文和英文句子分割
    # 中文：按。！？等分割
    # 英文：按. ! ?分割，但要处理缩写
    pattern = r'[。！？\.\!\?]+'
    sentences = re.split(pattern, text)
    sentences = [s.strip() for s in sentences if s.strip()]
    return sentences


def count_words(text: str) -> int:
    """统计词数（中文按字数，英文按单词数）"""
    # 中文字符
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    # 英文单词
    english_words = len(re.findall(r'\b[a-zA-Z]+\b', text))
    # 总词数
    return chinese_chars + english_words


def count_punctuation(text: str) -> int:
    """统计标点符号数量"""
    # 中文标点
    chinese_punc = len(re.findall(r'[，。！？、；：""''（）【】《》]', text))
    # 英文标点
    english_punc = len(re.findall(r'[,.\!?;:\'"()\[\]{}]', text))
    return chinese_punc + english_punc


def count_clauses(text: str) -> int:
    """统计从句数量（简化版）"""
    # 中文：通过逗号、分号等判断
    chinese_clauses = len(re.findall(r'[，、；]', text))
    # 英文：通过逗号判断
    english_clauses = len(re.findall(r',', text))
    return chinese_clauses + english_clauses


def extract_vocabulary(text: str) -> List[str]:
    """提取词汇列表"""
    # 中文词汇（简单按字分割，实际应使用分词工具）
    chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
    # 英文单词
    english_words = re.findall(r'\b[a-zA-Z]+\b', text)
    return chinese_chars + english_words


def count_personal_pronouns(text: str) -> int:
    """统计人称代词数量"""
    # 中文人称代词
    chinese_pronouns = len(re.findall(r'[你我他她它咱们您]', text))
    # 英文人称代词
    english_pronouns = len(re.findall(r'\b(I|you|he|she|it|we|they|me|him|her|us|them)\b', text, re.IGNORECASE))
    return chinese_pronouns + english_pronouns


def count_modal_verbs(text: str) -> int:
    """统计情态动词数量"""
    # 中文情态动词
    chinese_modals = len(re.findall(r'[应该可能必须能够可以需要]', text))
    # 英文情态动词
    english_modals = len(re.findall(r'\b(can|could|may|might|must|shall|should|will|would|need|dare)\b', text, re.IGNORECASE))
    return chinese_modals + english_modals


def count_conjunctions(text: str) -> int:
    """统计连词数量"""
    # 中文连词
    chinese_conjs = len(re.findall(r'[和与及或但可是然而因此所以如果虽然]', text))
    # 英文连词
    english_conjs = len(re.findall(r'\b(and|but|or|nor|for|yet|so|although|because|since|unless|while|whereas)\b', text, re.IGNORECASE))
    return chinese_conjs + english_conjs


def count_passive_voice(text: str) -> int:
    """统计被动语态数量（简化版）"""
    # 中文被动标记
    chinese_passive = len(re.findall(r'[被让给]', text))
    # 英文被动语态
    english_passive = len(re.findall(r'\b(am|is|are|was|were|been|being)\s+\w+ed\b', text, re.IGNORECASE))
    return chinese_passive + english_passive


def calculate_flesch_kincaid(text: str) -> float:
    """计算 Flesch-Kincaid 年级水平（简化版，适用于中文）"""
    sentences = split_sentences(text)
    words = count_words(text)
    syllables = count_words(text)  # 中文简化为字数
    
    if len(sentences) == 0 or words == 0:
        return 0.0
    
    # 简化公式
    avg_sentence_length = words / len(sentences)
    avg_syllables_per_word = syllables / words if words > 0 else 0
    
    # Flesch-Kincaid Grade Level
    fk_grade = 0.39 * avg_sentence_length + 11.8 * avg_syllables_per_word - 15.59
    return round(fk_grade, 2)


def _analyze_style_features_impl(text: str) -> str:
    """分析文本的可量化风格特征的实现"""
    try:
        if not text or not text.strip():
            return json.dumps({"error": "文本内容为空"}, ensure_ascii=False, indent=2)
        
        # 分割段落
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        # 分割句子
        sentences = split_sentences(text)
        
        # 提取词汇
        words = extract_vocabulary(text)
        
        # 统计词频
        word_freq = Counter(words)
        
        # 1. 基本信息
        basic_info = {
            "总词数": count_words(text),
            "总句数": len(sentences),
            "段落数": len(paragraphs)
        }
        
        # 2. 句法特征
        sentence_lengths = [count_words(s) for s in sentences]
        clause_counts = [count_clauses(s) for s in sentences]
        
        syntactic_features = {
            "平均句长": round(statistics.mean(sentence_lengths), 2) if sentence_lengths else 0,
            "句长标准差": round(statistics.stdev(sentence_lengths), 2) if len(sentence_lengths) > 1 else 0,
            "平均从句数": round(statistics.mean(clause_counts), 2) if clause_counts else 0,
            "标点密度": round(count_punctuation(text) / count_words(text), 4) if count_words(text) > 0 else 0
        }
        
        # 3. 词汇特征
        total_words = count_words(text)
        unique_words = len(set(words))
        
        # 高频词（出现次数 >= 3）
        high_freq_words = sum(1 for word, freq in word_freq.items() if freq >= 3)
        
        lexical_features = {
            "词汇丰富度": round(unique_words / total_words, 4) if total_words > 0 else 0,
            "高频词占比": f"{round(high_freq_words / unique_words * 100, 2)}%" if unique_words > 0 else "0%",
            "人称代词占比": f"{round(count_personal_pronouns(text) / total_words * 100, 2)}%" if total_words > 0 else "0%",
            "情态动词密度": f"{round(count_modal_verbs(text) / total_words * 100, 2)}%" if total_words > 0 else "0%"
        }
        
        # 4. 可读性特征
        readability_features = {
            "Flesch-Kincaid 等级": calculate_flesch_kincaid(text),
            "被动语态比例": f"{round(count_passive_voice(text) / total_words * 100, 2)}%" if total_words > 0 else "0%",
            "连词密度": f"{round(count_conjunctions(text) / total_words * 100, 2)}%" if total_words > 0 else "0%"
        }
        
        # 5. 结构特征
        sentences_per_paragraph = [len(split_sentences(p)) for p in paragraphs]
        
        structural_features = {
            "段落数": len(paragraphs),
            "段落平均句数": round(statistics.mean(sentences_per_paragraph), 2) if sentences_per_paragraph else 0
        }
        
        # 组合结果
        result = {
            "基本信息": basic_info,
            "句法特征": syntactic_features,
            "词汇特征": lexical_features,
            "可读性特征": readability_features,
            "结构特征": structural_features
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        return json.dumps({"error": f"风格特征分析失败：{str(e)}"}, ensure_ascii=False, indent=2)


@tool
def analyze_style_features(text: str) -> str:
    """
    分析文本的可量化风格特征。
    
    Args:
        text: 待分析的文本内容
    
    Returns:
        JSON 格式的风格特征分析结果，包含基本信息、句法特征、词汇特征、可读性特征、结构特征
    """
    ctx = request_context.get() or new_context(method="analyze_style_features")
    return _analyze_style_features_impl(text)


def _get_word_frequency_impl(text: str, top_n: int = 20) -> str:
    """统计文本中的高频词汇的实现"""
    try:
        if not text or not text.strip():
            return json.dumps({"error": "文本内容为空"}, ensure_ascii=False, indent=2)
        
        # 提取词汇
        words = extract_vocabulary(text)
        
        # 统计词频
        word_freq = Counter(words)
        
        # 获取高频词
        top_words = word_freq.most_common(top_n)
        
        # 转换为字典
        result = {word: freq for word, freq in top_words}
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        return json.dumps({"error": f"词频统计失败：{str(e)}"}, ensure_ascii=False, indent=2)


@tool
def get_word_frequency(text: str, top_n: int = 20) -> str:
    """
    统计文本中的高频词汇。
    
    Args:
        text: 待分析的文本内容
        top_n: 返回前 N 个高频词（默认 20）
    
    Returns:
        JSON 格式的词频统计结果
    """
    ctx = request_context.get() or new_context(method="get_word_frequency")
    return _get_word_frequency_impl(text, top_n)
