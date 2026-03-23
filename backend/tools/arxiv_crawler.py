"""
ArXiv爬虫工具
实现论文搜索、下载和元数据提取
"""

import arxiv
import time
import logging
from typing import List, Dict, Optional
from pathlib import Path
from functools import wraps

from config import settings

logger = logging.getLogger(__name__)


def rate_limit(func):
    """速率限制装饰器"""
    last_request_time = {"time": 0}

    @wraps(func)
    def wrapper(*args, **kwargs):
        elapsed = time.time() - last_request_time["time"]
        if elapsed < settings.arxiv_rate_limit_delay:
            sleep_time = settings.arxiv_rate_limit_delay - elapsed
            logger.debug(f"速率限制: 等待 {sleep_time:.2f}秒")
            time.sleep(sleep_time)

        last_request_time["time"] = time.time()
        return func(*args, **kwargs)

    return wrapper


class ArxivCrawler:
    """ArXiv论文爬虫"""

    def __init__(
        self,
        rate_limit_delay: Optional[float] = None,
        max_retries: Optional[int] = None,
    ):
        """
        初始化爬虫

        Args:
            rate_limit_delay: 请求间隔（秒）
            max_retries: 最大重试次数
        """
        self.rate_limit_delay = rate_limit_delay or settings.arxiv_rate_limit_delay
        self.max_retries = max_retries or settings.arxiv_max_retries
        logger.info(f"初始化ArXiv爬虫: 速率限制={self.rate_limit_delay}s")

    @rate_limit
    def search_papers(
        self,
        query: str,
        max_results: int = 10,
        sort_by: arxiv.SortCriterion = arxiv.SortCriterion.Relevance,
    ) -> List[Dict]:
        """
        搜索论文

        Args:
            query: 搜索查询
            max_results: 最大结果数
            sort_by: 排序方式

        Returns:
            论文元数据列表
        """
        logger.info(f"搜索论文: {query}, 最大结果数: {max_results}")

        try:
            search = arxiv.Search(
                query=query,
                max_results=min(max_results, settings.arxiv_max_results),
                sort_by=sort_by,
            )

            papers = []
            for paper in search.results():
                paper_data = {
                    "arxiv_id": paper.get_short_id(),
                    "entry_id": paper.entry_id,
                    "title": paper.title,
                    "authors": [author.name for author in paper.authors],
                    "abstract": paper.summary,
                    "published": paper.published.isoformat(),
                    "updated": paper.updated.isoformat(),
                    "categories": paper.categories,
                    "primary_category": paper.primary_category,
                    "pdf_url": paper.pdf_url,
                    "doi": paper.doi,
                    "journal_ref": paper.journal_ref,
                    "comment": paper.comment,
                }
                papers.append(paper_data)

            logger.info(f"成功获取 {len(papers)} 篇论文")
            return papers

        except Exception as e:
            logger.error(f"搜索失败: {str(e)}")
            raise

    @rate_limit
    def download_pdf(
        self,
        arxiv_id: str,
        save_dir: Optional[Path] = None,
    ) -> Optional[str]:
        """
        下载论文PDF

        Args:
            arxiv_id: ArXiv论文ID
            save_dir: 保存目录

        Returns:
            PDF文件路径，失败返回None
        """
        save_dir = save_dir or settings.pdf_storage_path
        save_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"下载PDF: {arxiv_id}")

        for attempt in range(self.max_retries):
            try:
                search = arxiv.Search(id_list=[arxiv_id])
                paper = next(search.results())

                # 下载PDF
                pdf_path = paper.download_pdf(dirpath=str(save_dir), filename=f"{arxiv_id}.pdf")
                logger.info(f"PDF下载成功: {pdf_path}")
                return pdf_path

            except StopIteration:
                logger.error(f"论文不存在: {arxiv_id}")
                return None

            except Exception as e:
                logger.warning(f"下载尝试 {attempt + 1} 失败: {str(e)}")
                if attempt < self.max_retries - 1:
                    wait_time = 2**attempt
                    time.sleep(wait_time)
                else:
                    logger.error(f"下载失败，已重试 {self.max_retries} 次")
                    return None

    def get_paper_metadata(self, arxiv_id: str) -> Optional[Dict]:
        """
        获取论文元数据

        Args:
            arxiv_id: ArXiv论文ID

        Returns:
            论文元数据字典
        """
        logger.info(f"获取论文元数据: {arxiv_id}")

        try:
            search = arxiv.Search(id_list=[arxiv_id])
            paper = next(search.results())

            metadata = {
                "arxiv_id": paper.get_short_id(),
                "entry_id": paper.entry_id,
                "title": paper.title,
                "authors": [author.name for author in paper.authors],
                "abstract": paper.summary,
                "published": paper.published.isoformat(),
                "updated": paper.updated.isoformat(),
                "categories": paper.categories,
                "primary_category": paper.primary_category,
                "pdf_url": paper.pdf_url,
                "doi": paper.doi,
                "journal_ref": paper.journal_ref,
                "comment": paper.comment,
            }

            logger.info(f"成功获取元数据: {metadata['title']}")
            return metadata

        except StopIteration:
            logger.error(f"论文不存在: {arxiv_id}")
            return None
        except Exception as e:
            logger.error(f"获取元数据失败: {str(e)}")
            return None


# 全局实例
arxiv_crawler = ArxivCrawler()
