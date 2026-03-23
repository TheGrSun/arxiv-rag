"""
搜索路由
处理论文搜索相关的API请求
"""

import logging
from fastapi import APIRouter, HTTPException

from api.models import SearchRequest, SearchResponse, PaperMetadata
from tools import arxiv_crawler

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/search", response_model=SearchResponse)
async def search_papers(request: SearchRequest):
    """
    搜索arXiv论文

    Args:
        request: 搜索请求

    Returns:
        搜索结果
    """
    logger.info(f"收到搜索请求: {request.query}")

    try:
        papers = arxiv_crawler.search_papers(
            query=request.query,
            max_results=request.max_results,
        )

        # 转换为响应模型
        paper_models = [PaperMetadata(**paper) for paper in papers]

        return SearchResponse(
            papers=paper_models,
            total=len(paper_models),
            query=request.query,
        )

    except Exception as e:
        logger.error(f"搜索失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")
