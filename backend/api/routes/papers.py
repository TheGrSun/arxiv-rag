"""
论文路由
处理论文索引和详情相关的API请求
"""

import logging
import time
from fastapi import APIRouter, HTTPException
from pathlib import Path

from api.models import IndexRequest, IndexResponse, PaperDetail
from agents import indexing_graph, create_initial_state
from tools import arxiv_crawler
from rag import vectorstore

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/papers/index", response_model=IndexResponse)
async def index_paper(request: IndexRequest):
    """
    索引论文（下载PDF、提取文本、向量化存储）

    Args:
        request: 索引请求

    Returns:
        索引结果
    """
    logger.info(f"收到索引请求: {request.arxiv_id}")

    try:
        start_time = time.time()

        # 创建初始状态
        initial_state = create_initial_state(query="", max_results=1)
        initial_state["selected_paper_id"] = request.arxiv_id

        # 获取论文元数据
        metadata = arxiv_crawler.get_paper_metadata(request.arxiv_id)
        if not metadata:
            raise HTTPException(status_code=404, detail=f"论文不存在: {request.arxiv_id}")

        initial_state["papers"] = [metadata]

        # 执行索引工作流
        result = indexing_graph.invoke(initial_state)

        # 检查是否有错误
        if result.get("error"):
            raise HTTPException(status_code=500, detail=result["error"])

        time_taken = time.time() - start_time

        return IndexResponse(
            status="success",
            arxiv_id=request.arxiv_id,
            chunks_indexed=result.get("num_chunks", 0),
            time_taken=round(time_taken, 2),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"索引失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"索引失败: {str(e)}")


@router.get("/papers/{arxiv_id}", response_model=PaperDetail)
async def get_paper_detail(arxiv_id: str):
    """
    获取论文详情

    Args:
        arxiv_id: ArXiv论文ID

    Returns:
        论文详情
    """
    logger.info(f"获取论文详情: {arxiv_id}")

    try:
        # 获取元数据
        metadata = arxiv_crawler.get_paper_metadata(arxiv_id)
        if not metadata:
            raise HTTPException(status_code=404, detail=f"论文不存在: {arxiv_id}")

        # 检查PDF是否存在
        from config import settings

        pdf_path = settings.pdf_storage_path / f"{arxiv_id}.pdf"
        pdf_exists = pdf_path.exists()

        # 检查是否已索引（通过查询向量存储）
        try:
            results = vectorstore.similarity_search(
                query=metadata["title"], k=1, filter={"arxiv_id": arxiv_id}
            )
            indexed = len(results) > 0
            chunks_count = len(results) if indexed else None
        except:
            indexed = False
            chunks_count = None

        return PaperDetail(
            arxiv_id=arxiv_id,
            title=metadata["title"],
            authors=metadata["authors"],
            abstract=metadata["abstract"],
            published=metadata["published"],
            pdf_path=str(pdf_path) if pdf_exists else None,
            indexed=indexed,
            chunks_count=chunks_count,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取论文详情失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取论文详情失败: {str(e)}")
