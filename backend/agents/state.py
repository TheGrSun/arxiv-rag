"""
LangGraph状态定义
定义智能体工作流的状态Schema
"""

from typing import TypedDict, List, Optional, Dict, Any
from langchain_core.documents import Document


class AgentState(TypedDict):
    """智能体状态"""

    # 搜索阶段
    query: str  # 用户查询
    max_results: int  # 最大结果数
    papers: List[Dict[str, Any]]  # 搜索到的论文列表

    # 选择和下载阶段
    selected_paper_id: Optional[str]  # 选中的论文ID
    pdf_path: Optional[str]  # PDF文件路径

    # 文本提取阶段
    extracted_text: Optional[str]  # 提取的文本
    text_length: Optional[int]  # 文本长度

    # 分块阶段
    chunks: List[str]  # 文本分块
    num_chunks: Optional[int]  # 分块数量

    # 索引阶段
    documents: List[Document]  # 文档对象列表
    vector_ids: List[str]  # 向量ID列表
    indexed: bool  # 是否已索引

    # 问答阶段
    question: Optional[str]  # 用户问题
    retrieved_docs: List[Document]  # 检索到的文档
    context: Optional[str]  # 上下文
    answer: Optional[str]  # 最终答案

    # 错误处理
    error: Optional[str]  # 错误信息
    status: str  # 当前状态: pending, processing, completed, failed


def create_initial_state(query: str, max_results: int = 10) -> AgentState:
    """
    创建初始状态

    Args:
        query: 搜索查询
        max_results: 最大结果数

    Returns:
        初始状态字典
    """
    return AgentState(
        query=query,
        max_results=max_results,
        papers=[],
        selected_paper_id=None,
        pdf_path=None,
        extracted_text=None,
        text_length=None,
        chunks=[],
        num_chunks=None,
        documents=[],
        vector_ids=[],
        indexed=False,
        question=None,
        retrieved_docs=[],
        context=None,
        answer=None,
        error=None,
        status="pending",
    )
