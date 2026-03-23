"""
配置管理模块
使用pydantic-settings管理环境变量和配置
"""

from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # 硅基流动API配置
    siliconflow_api_key: str
    siliconflow_base_url: str = "https://api.siliconflow.cn/v1"

    # 模型配置
    llm_model: str = "Qwen/Qwen2.5-7B-Instruct"
    embedding_model: str = "BAAI/bge-large-zh-v1.5"
    llm_temperature: float = 0.7
    llm_max_tokens: int = 2000

    # ChromaDB配置
    chroma_persist_dir: str = "./data/chroma_db"
    chroma_collection_name: str = "arxiv_papers"

    # PDF存储配置
    pdf_storage_dir: str = "./papers"

    # 文本分块配置
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # API配置
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    api_reload: bool = True

    # 日志配置
    log_level: str = "INFO"

    # ArXiv爬虫配置
    arxiv_rate_limit_delay: float = 3.0
    arxiv_max_retries: int = 3
    arxiv_max_results: int = 50

    @property
    def chroma_persist_path(self) -> Path:
        """ChromaDB持久化路径"""
        return Path(self.chroma_persist_dir)

    @property
    def pdf_storage_path(self) -> Path:
        """PDF存储路径"""
        return Path(self.pdf_storage_dir)

    def ensure_directories(self) -> None:
        """确保必要的目录存在"""
        self.chroma_persist_path.mkdir(parents=True, exist_ok=True)
        self.pdf_storage_path.mkdir(parents=True, exist_ok=True)
        Path("./data/cache").mkdir(parents=True, exist_ok=True)


# 全局配置实例
settings = Settings()

# 确保目录存在
settings.ensure_directories()
