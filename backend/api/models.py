"""
Pydantic模型定义
定义API请求和响应的数据模型
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class PaperMetadata(BaseModel):
    """论文元数据"""

    arxiv_id: str = Field(..., description="ArXiv论文ID")
    title: str = Field(..., description="论文标题")
    authors: List[str] = Field(..., description="作者列表")
    abstract: str = Field(..., description="摘要")
    published: str = Field(..., description="发布日期")
    updated: str = Field(..., description="更新日期")
    categories: List[str] = Field(..., description="分类列表")
    primary_category: str = Field(..., description="主要分类")
    pdf_url: str = Field(..., description="PDF链接")
    doi: Optional[str] = Field(None, description="DOI")
    journal_ref: Optional[str] = Field(None, description="期刊引用")
    comment: Optional[str] = Field(None, description="备注")


class SearchRequest(BaseModel):
    """搜索请求"""

    query: str = Field(..., description="搜索查询", min_length=1)
    max_results: int = Field(10, description="最大结果数", ge=1, le=50)


class SearchResponse(BaseModel):
    """搜索响应"""

    papers: List[PaperMetadata] = Field(..., description="论文列表")
    total: int = Field(..., description="结果总数")
    query: str = Field(..., description="搜索查询")


class IndexRequest(BaseModel):
    """索引请求"""

    arxiv_id: str = Field(..., description="ArXiv论文ID")


class IndexResponse(BaseModel):
    """索引响应"""

    status: str = Field(..., description="状态")
    arxiv_id: str = Field(..., description="ArXiv论文ID")
    chunks_indexed: int = Field(..., description="索引的分块数")
    time_taken: float = Field(..., description="耗时（秒）")


class ChatRequest(BaseModel):
    """问答请求"""

    paper_id: str = Field(..., description="论文ID")
    question: str = Field(..., description="问题", min_length=1)


class ChatResponse(BaseModel):
    """问答响应"""

    answer: str = Field(..., description="答案")
    paper_id: str = Field(..., description="论文ID")
    question: str = Field(..., description="问题")
    retrieved_chunks: int = Field(..., description="检索的分块数")


class PaperDetail(BaseModel):
    """论文详情"""

    arxiv_id: str = Field(..., description="ArXiv论文ID")
    title: str = Field(..., description="论文标题")
    authors: List[str] = Field(..., description="作者列表")
    abstract: str = Field(..., description="摘要")
    published: str = Field(..., description="发布日期")
    pdf_path: Optional[str] = Field(None, description="PDF路径")
    indexed: bool = Field(False, description="是否已索引")
    chunks_count: Optional[int] = Field(None, description="分块数量")
    created_at: Optional[datetime] = Field(None, description="创建时间")


class ErrorResponse(BaseModel):
    """错误响应"""

    error: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(None, description="详细信息")
    status_code: int = Field(..., description="状态码")
