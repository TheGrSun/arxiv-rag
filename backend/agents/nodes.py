"""
LangGraph节点实现
实现智能体工作流的各个节点
"""

import logging
from typing import Dict, Any
from langchain_core.documents import Document

from tools import arxiv_crawler, pdf_extractor
from rag import text_splitter, vectorstore
from .state import AgentState

logger = logging.getLogger(__name__)


def search_node(state: AgentState) -> Dict[str, Any]:
    """
    搜索节点：搜索ArXiv论文

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    logger.info(f"执行搜索节点: {state['query']}")

    try:
        papers = arxiv_crawler.search_papers(
            query=state["query"],
            max_results=state["max_results"],
        )

        return {
            "papers": papers,
            "status": "searched",
        }

    except Exception as e:
        logger.error(f"搜索失败: {str(e)}")
        return {
            "error": f"搜索失败: {str(e)}",
            "status": "failed",
        }


def download_node(state: AgentState) -> Dict[str, Any]:
    """
    下载节点：下载选中的论文PDF

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    arxiv_id = state.get("selected_paper_id")
    if not arxiv_id:
        return {
            "error": "未选择论文",
            "status": "failed",
        }

    logger.info(f"执行下载节点: {arxiv_id}")

    try:
        pdf_path = arxiv_crawler.download_pdf(arxiv_id)

        if not pdf_path:
            return {
                "error": f"下载失败: {arxiv_id}",
                "status": "failed",
            }

        return {
            "pdf_path": pdf_path,
            "status": "downloaded",
        }

    except Exception as e:
        logger.error(f"下载失败: {str(e)}")
        return {
            "error": f"下载失败: {str(e)}",
            "status": "failed",
        }


def extract_node(state: AgentState) -> Dict[str, Any]:
    """
    提取节点：从PDF提取文本

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    pdf_path = state.get("pdf_path")
    if not pdf_path:
        return {
            "error": "PDF路径不存在",
            "status": "failed",
        }

    logger.info(f"执行提取节点: {pdf_path}")

    try:
        text = pdf_extractor.extract_text(pdf_path)

        if not text:
            return {
                "error": "文本提取失败",
                "status": "failed",
            }

        return {
            "extracted_text": text,
            "text_length": len(text),
            "status": "extracted",
        }

    except Exception as e:
        logger.error(f"提取失败: {str(e)}")
        return {
            "error": f"提取失败: {str(e)}",
            "status": "failed",
        }


def chunk_node(state: AgentState) -> Dict[str, Any]:
    """
    分块节点：将文本分块

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    text = state.get("extracted_text")
    if not text:
        return {
            "error": "文本不存在",
            "status": "failed",
        }

    logger.info("执行分块节点")

    try:
        chunks = text_splitter.split_text(text)

        # 获取论文元数据
        arxiv_id = state.get("selected_paper_id")
        papers = state.get("papers", [])
        paper_metadata = next((p for p in papers if p["arxiv_id"] == arxiv_id), {})

        # 创建文档对象
        documents = []
        for i, chunk in enumerate(chunks):
            doc = Document(
                page_content=chunk,
                metadata={
                    "arxiv_id": arxiv_id,
                    "chunk_index": i,
                    "title": paper_metadata.get("title", ""),
                    "authors": ", ".join(paper_metadata.get("authors", [])),
                    "published": paper_metadata.get("published", ""),
                },
            )
            documents.append(doc)

        return {
            "chunks": chunks,
            "num_chunks": len(chunks),
            "documents": documents,
            "status": "chunked",
        }

    except Exception as e:
        logger.error(f"分块失败: {str(e)}")
        return {
            "error": f"分块失败: {str(e)}",
            "status": "failed",
        }


def index_node(state: AgentState) -> Dict[str, Any]:
    """
    索引节点：将文档向量化并存储到ChromaDB

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    documents = state.get("documents", [])
    if not documents:
        return {
            "error": "文档不存在",
            "status": "failed",
        }

    logger.info(f"执行索引节点: {len(documents)} 个文档")

    try:
        vector_ids = vectorstore.add_documents(documents)

        return {
            "vector_ids": vector_ids,
            "indexed": True,
            "status": "indexed",
        }

    except Exception as e:
        logger.error(f"索引失败: {str(e)}")
        return {
            "error": f"索引失败: {str(e)}",
            "status": "failed",
        }


def retrieve_node(state: AgentState) -> Dict[str, Any]:
    """
    检索节点：根据问题检索相关文档

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    question = state.get("question")
    if not question:
        return {
            "error": "问题不存在",
            "status": "failed",
        }

    arxiv_id = state.get("selected_paper_id")
    logger.info(f"执行检索节点: {question}")

    try:
        # 使用MMR检索以获得多样性
        retrieved_docs = vectorstore.max_marginal_relevance_search(
            query=question,
            k=4,
            fetch_k=10,
            lambda_mult=0.5,
        )

        # 过滤只保留当前论文的文档
        if arxiv_id:
            retrieved_docs = [
                doc for doc in retrieved_docs if doc.metadata.get("arxiv_id") == arxiv_id
            ]

        # 构建上下文
        context = "\n\n".join([doc.page_content for doc in retrieved_docs])

        return {
            "retrieved_docs": retrieved_docs,
            "context": context,
            "status": "retrieved",
        }

    except Exception as e:
        logger.error(f"检索失败: {str(e)}")
        return {
            "error": f"检索失败: {str(e)}",
            "status": "failed",
        }


def generate_node(state: AgentState) -> Dict[str, Any]:
    """
    生成节点：使用LLM生成答案

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    question = state.get("question")
    context = state.get("context")

    if not question or not context:
        return {
            "error": "问题或上下文不存在",
            "status": "failed",
        }

    logger.info("执行生成节点")

    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.prompts import ChatPromptTemplate
        from config import settings

        # 初始化LLM
        llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
            openai_api_key=settings.siliconflow_api_key,
            openai_api_base=settings.siliconflow_base_url,
        )

        # 创建提示模板
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "你是一个专业的学术论文分析助手。请根据提供的论文内容回答用户的问题。",
                ),
                (
                    "user",
                    "论文内容：\n{context}\n\n问题：{question}\n\n请提供详细的回答：",
                ),
            ]
        )

        # 生成答案
        chain = prompt | llm
        response = chain.invoke({"context": context, "question": question})

        answer = response.content

        return {
            "answer": answer,
            "status": "completed",
        }

    except Exception as e:
        logger.error(f"生成失败: {str(e)}")
        return {
            "error": f"生成失败: {str(e)}",
            "status": "failed",
        }
