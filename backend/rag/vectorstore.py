"""
向量存储模块
ChromaDB封装和管理
"""

from typing import List, Optional, Dict, Any
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
import chromadb
from chromadb.config import Settings as ChromaSettings
import logging

from config import settings
from .embeddings import embeddings

logger = logging.getLogger(__name__)


class ChromaVectorStore:
    """ChromaDB向量存储管理器"""

    def __init__(
        self,
        collection_name: str | None = None,
        persist_directory: str | None = None,
        embedding_function: Any | None = None,
    ):
        """
        初始化ChromaDB向量存储

        Args:
            collection_name: 集合名称
            persist_directory: 持久化目录
            embedding_function: Embedding函数
        """
        self.collection_name = collection_name or settings.chroma_collection_name
        self.persist_directory = persist_directory or str(settings.chroma_persist_path)
        self.embedding_function = embedding_function or embeddings.embeddings

        logger.info(f"初始化ChromaDB: {self.persist_directory}")

        # 创建ChromaDB客户端
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True,
            ),
        )

        # 初始化向量存储
        self.vectorstore = Chroma(
            client=self.client,
            collection_name=self.collection_name,
            embedding_function=self.embedding_function,
            collection_metadata={"hnsw:space": "cosine"},
        )

        logger.info(f"ChromaDB初始化完成，集合: {self.collection_name}")

    def add_documents(
        self,
        documents: List[Document],
        batch_size: int = 100,
        ids: Optional[List[str]] = None,
    ) -> List[str]:
        """
        添加文档到向量存储

        Args:
            documents: 文档列表
            batch_size: 批处理大小
            ids: 文档ID列表

        Returns:
            添加的文档ID列表
        """
        logger.info(f"开始添加{len(documents)}个文档到向量存储")
        all_ids = []

        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]
            batch_ids = ids[i : i + batch_size] if ids else None

            added_ids = self.vectorstore.add_documents(documents=batch, ids=batch_ids)
            all_ids.extend(added_ids)

            logger.debug(f"批次 {i // batch_size + 1}: 添加了{len(batch)}个文档")

        logger.info(f"成功添加{len(all_ids)}个文档")
        return all_ids

    def similarity_search(
        self,
        query: str,
        k: int = 4,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Document]:
        """
        相似度搜索

        Args:
            query: 查询文本
            k: 返回结果数量
            filter: 元数据过滤器

        Returns:
            相似文档列表
        """
        logger.debug(f"执行相似度搜索: {query[:50]}..., k={k}")
        results = self.vectorstore.similarity_search(query=query, k=k, filter=filter)
        logger.info(f"搜索完成，返回{len(results)}个结果")
        return results

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 4,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[tuple[Document, float]]:
        """
        带分数的相似度搜索

        Args:
            query: 查询文本
            k: 返回结果数量
            filter: 元数据过滤器

        Returns:
            (文档, 分数)元组列表
        """
        logger.debug(f"执行带分数的相似度搜索: {query[:50]}..., k={k}")
        results = self.vectorstore.similarity_search_with_score(query=query, k=k, filter=filter)
        logger.info(f"搜索完成，返回{len(results)}个结果")
        return results

    def max_marginal_relevance_search(
        self,
        query: str,
        k: int = 4,
        fetch_k: int = 20,
        lambda_mult: float = 0.5,
    ) -> List[Document]:
        """
        最大边际相关性搜索（MMR）

        Args:
            query: 查询文本
            k: 返回结果数量
            fetch_k: 候选文档数量
            lambda_mult: 多样性参数 (0=最大多样性, 1=最大相关性)

        Returns:
            文档列表
        """
        logger.debug(f"执行MMR搜索: {query[:50]}..., k={k}, fetch_k={fetch_k}")
        results = self.vectorstore.max_marginal_relevance_search(
            query=query,
            k=k,
            fetch_k=fetch_k,
            lambda_mult=lambda_mult,
        )
        logger.info(f"MMR搜索完成，返回{len(results)}个结果")
        return results

    def as_retriever(self, **kwargs: Any) -> Any:
        """
        转换为Retriever

        Args:
            **kwargs: Retriever参数

        Returns:
            Retriever实例
        """
        return self.vectorstore.as_retriever(**kwargs)

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        获取集合统计信息

        Returns:
            统计信息字典
        """
        collection = self.client.get_collection(self.collection_name)
        stats = {
            "name": collection.name,
            "count": collection.count(),
            "metadata": collection.metadata,
        }
        logger.info(f"集合统计: {stats}")
        return stats

    def delete_collection(self) -> None:
        """删除集合"""
        logger.warning(f"删除集合: {self.collection_name}")
        self.client.delete_collection(self.collection_name)
        logger.info("集合已删除")


# 全局实例
vectorstore = ChromaVectorStore()
