"""
LangGraph工作流定义
实现智能体的状态图和工作流编排
"""

import logging
from typing import Literal
from langgraph.graph import StateGraph, END
try:
    from langgraph.checkpoint.sqlite import SqliteSaver
except ImportError:
    from langgraph_checkpoint_sqlite import SqliteSaver

from .state import AgentState, create_initial_state
from .nodes import (
    search_node,
    download_node,
    extract_node,
    chunk_node,
    index_node,
    retrieve_node,
    generate_node,
)

logger = logging.getLogger(__name__)


def should_continue_after_search(state: AgentState) -> Literal["end", "continue"]:
    """
    判断搜索后是否继续

    Args:
        state: 当前状态

    Returns:
        "end" 或 "continue"
    """
    if state.get("error") or not state.get("papers"):
        return "end"
    return "continue"


def should_continue_after_download(state: AgentState) -> Literal["end", "continue"]:
    """
    判断下载后是否继续

    Args:
        state: 当前状态

    Returns:
        "end" 或 "continue"
    """
    if state.get("error") or not state.get("pdf_path"):
        return "end"
    return "continue"


def create_indexing_workflow() -> StateGraph:
    """
    创建论文索引工作流

    Returns:
        StateGraph实例
    """
    logger.info("创建论文索引工作流")

    # 创建状态图
    workflow = StateGraph(AgentState)

    # 添加节点
    workflow.add_node("search", search_node)
    workflow.add_node("download", download_node)
    workflow.add_node("extract", extract_node)
    workflow.add_node("chunk", chunk_node)
    workflow.add_node("index", index_node)

    # 设置入口点
    workflow.set_entry_point("search")

    # 添加边
    workflow.add_conditional_edges(
        "search",
        should_continue_after_search,
        {
            "continue": "download",
            "end": END,
        },
    )

    workflow.add_conditional_edges(
        "download",
        should_continue_after_download,
        {
            "continue": "extract",
            "end": END,
        },
    )

    workflow.add_edge("extract", "chunk")
    workflow.add_edge("chunk", "index")
    workflow.add_edge("index", END)

    logger.info("论文索引工作流创建完成")
    return workflow


def create_qa_workflow() -> StateGraph:
    """
    创建问答工作流

    Returns:
        StateGraph实例
    """
    logger.info("创建问答工作流")

    # 创建状态图
    workflow = StateGraph(AgentState)

    # 添加节点
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("generate", generate_node)

    # 设置入口点
    workflow.set_entry_point("retrieve")

    # 添加边
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)

    logger.info("问答工作流创建完成")
    return workflow


def create_full_workflow() -> StateGraph:
    """
    创建完整工作流（搜索→索引→问答）

    Returns:
        StateGraph实例
    """
    logger.info("创建完整工作流")

    # 创建状态图
    workflow = StateGraph(AgentState)

    # 添加所有节点
    workflow.add_node("search", search_node)
    workflow.add_node("download", download_node)
    workflow.add_node("extract", extract_node)
    workflow.add_node("chunk", chunk_node)
    workflow.add_node("index", index_node)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("generate", generate_node)

    # 设置入口点
    workflow.set_entry_point("search")

    # 添加边
    workflow.add_conditional_edges(
        "search",
        should_continue_after_search,
        {
            "continue": "download",
            "end": END,
        },
    )

    workflow.add_conditional_edges(
        "download",
        should_continue_after_download,
        {
            "continue": "extract",
            "end": END,
        },
    )

    workflow.add_edge("extract", "chunk")
    workflow.add_edge("chunk", "index")
    workflow.add_edge("index", "retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)

    logger.info("完整工作流创建完成")
    return workflow


# 创建持久化检查点（暂时禁用以简化启动）
# checkpointer = SqliteSaver.from_conn_string("./data/state.db")

# 编译工作流（不使用checkpointer）
indexing_graph = create_indexing_workflow().compile()
qa_graph = create_qa_workflow().compile()
full_graph = create_full_workflow().compile()

logger.info("所有工作流编译完成")
