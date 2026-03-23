"""
论文路由
处理论文索引和详情相关的API请求
"""

import logging
import time
from fastapi import APIRouter, HTTPException
from pathlib import Path
from langchain_core.documents import Document

from api.models import IndexRequest, IndexResponse, PaperDetail
from tools import arxiv_crawler, pdf_extractor
from rag import vectorstore, text_splitter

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

        # 1. 获取论文元数据
        metadata = arxiv_crawler.get_paper_metadata(request.arxiv_id)
        if not metadata:
            raise HTTPException(status_code=404, detail=f"论文不存在: {request.arxiv_id}")

        # 2. 下载PDF
        pdf_path = arxiv_crawler.download_pdf(request.arxiv_id)
        if not pdf_path:
            raise HTTPException(status_code=500, detail=f"PDF下载失败: {request.arxiv_id}")

        # 3. 提取文本
        text = pdf_extractor.extract_text(pdf_path)
        if not text:
            raise HTTPException(status_code=500, detail=f"文本提取失败: {request.arxiv_id}")

        # 4. 分块
        chunks = text_splitter.split_text(text)

        # 5. 创建文档对象
        documents = []
        for i, chunk in enumerate(chunks):
            doc = Document(
                page_content=chunk,
                metadata={
                    "arxiv_id": request.arxiv_id,
                    "chunk_index": i,
                    "title": metadata.get("title", ""),
                    "authors": ", ".join(metadata.get("authors", [])),
                    "published": metadata.get("published", ""),
                },
            )
            documents.append(doc)

        # 6. 向量化存储（分批处理，每批最多32个）
        batch_size = 32
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            vectorstore.add_documents(batch)

        time_taken = time.time() - start_time

        return IndexResponse(
            status="success",
            arxiv_id=request.arxiv_id,
            chunks_indexed=len(documents),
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
