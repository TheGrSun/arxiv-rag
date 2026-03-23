"""
文本分块模块
实现智能文本分块策略
"""

from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import logging

from config import settings

logger = logging.getLogger(__name__)


class SmartTextSplitter:
    """智能文本分块器"""

    def __init__(
        self,
        chunk_size: int | None = None,
        chunk_overlap: int | None = None,
        separators: List[str] | None = None,
    ):
        """
        初始化文本分块器

        Args:
            chunk_size: 分块大小，默认使用配置文件中的值
            chunk_overlap: 重叠大小，默认使用配置文件中的值
            separators: 分隔符列表，默认使用学术论文优化的分隔符
        """
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

        # 学术论文优化的分隔符
        self.separators = separators or [
            "\n\n\n",  # 章节分隔
            "\n\n",  # 段落分隔
            "\n",  # 行分隔
            ". ",  # 句子分隔
            ", ",  # 子句分隔
            " ",  # 单词分隔
            "",  # 字符分隔
        ]

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=self.separators,
            length_function=len,
            is_separator_regex=False,
        )

        logger.info(
            f"初始化文本分块器: chunk_size={self.chunk_size}, "
            f"chunk_overlap={self.chunk_overlap}"
        )

    def split_text(self, text: str) -> List[str]:
        """
        分割文本

        Args:
            text: 原始文本

        Returns:
            分块后的文本列表
        """
        logger.debug(f"分割文本，长度: {len(text)}")
        chunks = self.splitter.split_text(text)
        logger.info(f"文本分割完成，生成{len(chunks)}个分块")
        return chunks

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        分割文档

        Args:
            documents: 文档列表

        Returns:
            分块后的文档列表
        """
        logger.debug(f"分割{len(documents)}个文档")
        split_docs = self.splitter.split_documents(documents)
        logger.info(f"文档分割完成，生成{len(split_docs)}个分块")
        return split_docs

    def create_documents(
        self, texts: List[str], metadatas: List[dict] | None = None
    ) -> List[Document]:
        """
        创建并分割文档

        Args:
            texts: 文本列表
            metadatas: 元数据列表

        Returns:
            分块后的文档列表
        """
        logger.debug(f"创建并分割{len(texts)}个文档")
        documents = self.splitter.create_documents(texts, metadatas=metadatas)
        logger.info(f"文档创建完成，生成{len(documents)}个分块")
        return documents


# 全局实例
text_splitter = SmartTextSplitter()
