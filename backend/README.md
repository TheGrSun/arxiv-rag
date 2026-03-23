# ArXiv RAG智能体 - 后端服务

基于LangChain/LangGraph的智能体系统，使用RAG技术自动爬取、索引和分析arXiv论文。

## 功能特性

- 🔍 **智能搜索**: 使用arXiv官方API搜索论文
- 📥 **自动下载**: 自动下载PDF并永久存储
- 📝 **文本提取**: 使用PyMuPDF提取PDF文本内容
- 🧠 **向量化存储**: 使用ChromaDB存储论文向量
- 💬 **智能问答**: 基于RAG的论文问答系统
- 🔄 **工作流编排**: 使用LangGraph编排复杂工作流

## 快速开始

### 1. 安装依赖

```bash
# 激活虚拟环境 (Windows)
venv\Scripts\activate

# 安装依赖
uv pip install -e .
```

### 2. 启动服务

```bash
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

服务将在 http://127.0.0.1:8000 启动

## API文档

访问 http://127.0.0.1:8000/docs 查看完整API文档
