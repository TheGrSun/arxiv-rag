"""
PDF文本提取工具
使用PyMuPDF提取PDF文本内容
"""

import fitz  # PyMuPDF
import logging
from pathlib import Path
from typing import Optional, Dict

logger = logging.getLogger(__name__)


class PDFExtractor:
    """PDF文本提取器"""

    def __init__(self):
        """初始化PDF提取器"""
        logger.info("初始化PDF提取器")

    def extract_text(self, pdf_path: str | Path) -> Optional[str]:
        """
        从PDF提取文本

        Args:
            pdf_path: PDF文件路径

        Returns:
            提取的文本内容，失败返回None
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            logger.error(f"PDF文件不存在: {pdf_path}")
            return None

        logger.info(f"提取PDF文本: {pdf_path.name}")

        try:
            doc = fitz.open(pdf_path)
            full_text = ""

            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                full_text += text

            doc.close()

            logger.info(f"成功提取文本，长度: {len(full_text)} 字符")
            return full_text

        except Exception as e:
            logger.error(f"PDF文本提取失败: {str(e)}")
            return None

    def extract_with_metadata(self, pdf_path: str | Path) -> Optional[Dict]:
        """
        提取PDF文本和元数据

        Args:
            pdf_path: PDF文件路径

        Returns:
            包含文本和元数据的字典
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            logger.error(f"PDF文件不存在: {pdf_path}")
            return None

        logger.info(f"提取PDF文本和元数据: {pdf_path.name}")

        try:
            doc = fitz.open(pdf_path)
            full_text = ""

            # 提取文本
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                full_text += text

            # 提取元数据
            metadata = {
                "num_pages": len(doc),
                "file_size": pdf_path.stat().st_size,
                "pdf_metadata": doc.metadata,
            }

            doc.close()

            result = {
                "text": full_text,
                "metadata": metadata,
            }

            logger.info(
                f"成功提取，页数: {metadata['num_pages']}, "
                f"文本长度: {len(full_text)} 字符"
            )
            return result

        except Exception as e:
            logger.error(f"PDF提取失败: {str(e)}")
            return None


# 全局实例
pdf_extractor = PDFExtractor()
