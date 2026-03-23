"""
FastAPI主应用
定义API服务的入口点和配置
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from api.routes import search, papers, chat

# 配置日志
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("启动ArXiv RAG智能体后端服务")
    logger.info(f"API地址: http://{settings.api_host}:{settings.api_port}")
    logger.info(f"ChromaDB路径: {settings.chroma_persist_path}")
    logger.info(f"PDF存储路径: {settings.pdf_storage_path}")

    # 确保目录存在
    settings.ensure_directories()

    yield

    logger.info("关闭ArXiv RAG智能体后端服务")


# 创建FastAPI应用
app = FastAPI(
    title="ArXiv RAG智能体API",
    description="基于LangChain和RAG的arXiv论文检索和分析智能体",
    version="0.1.0",
    lifespan=lifespan,
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(search.router, prefix="/api", tags=["搜索"])
app.include_router(papers.router, prefix="/api", tags=["论文"])
app.include_router(chat.router, prefix="/api", tags=["问答"])


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "ArXiv RAG智能体API",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {
        "status": "healthy",
        "chroma_path": str(settings.chroma_persist_path),
        "pdf_path": str(settings.pdf_storage_path),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
    )
