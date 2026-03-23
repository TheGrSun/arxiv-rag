"""
Embedding模型封装
支持硅基流动API的Qwen Embedding模型
"""

from typing import List
from langchain_openai import OpenAIEmbeddings
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import requests
import logging

from config import settings

logger = logging.getLogger(__name__)


class SiliconFlowEmbeddings:
    """硅基流动Embeddings封装类"""

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
    ):
        """
        初始化Embeddings

        Args:
            model: 模型名称，默认使用配置文件中的模型
            api_key: API密钥，默认使用配置文件中的密钥
            base_url: API基础URL，默认使用配置文件中的URL
        """
        self.model = model or settings.embedding_model
        self.api_key = api_key or settings.siliconflow_api_key
        self.base_url = base_url or settings.siliconflow_base_url

        logger.info(f"初始化Embedding模型: {self.model}")

        self.embeddings = OpenAIEmbeddings(
            model=self.model,
            openai_api_key=self.api_key,
            openai_api_base=self.base_url,
        )

    @retry(
        stop=stop_after_attempt(settings.arxiv_max_retries),
        wait=wait_exponential(min=1, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException, TimeoutError)),
    )
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        批量生成文档embeddings

        Args:
            texts: 文本列表

        Returns:
            embeddings向量列表
        """
        try:
            logger.debug(f"生成{len(texts)}个文档的embeddings")
            return self.embeddings.embed_documents(texts)
        except Exception as e:
            logger.error(f"文档embedding错误: {str(e)}")
            raise

    @retry(
        stop=stop_after_attempt(settings.arxiv_max_retries),
        wait=wait_exponential(min=1, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException, TimeoutError)),
    )
    def embed_query(self, text: str) -> List[float]:
        """
        生成查询embedding

        Args:
            text: 查询文本

        Returns:
            embedding向量
        """
        try:
            logger.debug(f"生成查询embedding: {text[:50]}...")
            return self.embeddings.embed_query(text)
        except Exception as e:
            logger.error(f"查询embedding错误: {str(e)}")
            raise


# 全局实例
embeddings = SiliconFlowEmbeddings()
