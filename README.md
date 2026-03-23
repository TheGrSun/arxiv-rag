# ArXiv论文检索和分析智能体

基于LangChain/LangGraph的智能体系统，使用RAG技术自动爬取、索引和分析arXiv论文，提供智能问答功能。

## 功能特性

- **智能论文搜索**: 使用arXiv官方API搜索学术论文
- **自动下载存储**: 自动下载PDF并永久本地存储
- **向量化索引**: 使用ChromaDB + Qwen Embedding进行向量化存储
- **AI智能问答**: 基于RAG技术的论文内容问答
- **工作流编排**: 使用LangGraph编排复杂的智能体工作流
- **命令行交互**: 简洁高效的CLI交互界面

## 系统架构

```
CLI (cli.py) ←→ 后端API (FastAPI) ←→ LangGraph智能体
                                        ↓
                                  ┌─────┴─────┐
                                  │           │
                            ChromaDB    硅基流动API
                            向量存储    (Qwen模型)
```

## 技术栈

- Python 3.10+
- LangChain 0.2+ / LangGraph 0.2+
- FastAPI + Uvicorn
- ChromaDB（向量存储）
- 硅基流动API（Qwen模型）
- PyMuPDF（PDF处理）

## 快速开始

### 环境要求

- Windows 10/11
- Python 3.10+
- 8GB+ RAM
- 20GB+ 磁盘空间

### 1. 安装依赖

```bash
pip install langchain langchain-community langchain-openai langgraph fastapi uvicorn chromadb arxiv pymupdf pydantic pydantic-settings python-dotenv httpx tenacity python-multipart sse-starlette
```

### 2. 配置API密钥

编辑 `backend/.env` 文件，确认API密钥已正确填写：

```env
SILICONFLOW_API_KEY=你的硅基流动API密钥
```

### 3. 启动后端服务

```bash
cd backend
python -m uvicorn api.main:app --host 127.0.0.1 --port 8001
```

后端服务将在 http://127.0.0.1:8001 启动。

### 4. 运行命令行交互

新开一个终端窗口：

```bash
python cli.py
```

## 使用教程

### 命令行交互界面

启动 `cli.py` 后，可以使用以下命令：

| 命令 | 说明 | 示例 |
|------|------|------|
| `search <query>` | 搜索论文 | `search transformer` |
| `show <编号\|arxiv_id>` | 显示论文详情 | `show 1` |
| `index <arxiv_id>` | 索引论文（用于RAG） | `index 1706.03762` |
| `ask <question>` | RAG问答 | `ask 什么是attention？` |
| `help` | 显示帮助 | `help` |
| `exit` | 退出 | `exit` |

### 完整使用流程

```
============================================================
ArXiv RAG 命令行交互界面
============================================================

提示: 输入 'help' 查看可用命令
✓ 后端服务已连接

>>> search transformer attention mechanism
找到 10 篇论文：
------------------------------------------------------------

1. Attention Is All You Need
   ArXiv ID: 1706.03762
   作者: Ashish Vaswani, Noam Shazeer, Niki Parmar
   发布日期: 2017-06-12
   分类: cs.CL, cs.LG
   摘要: The dominant sequence transduction models are based on...

>>> show 1
============================================================
标题: Attention Is All You Need
============================================================
ArXiv ID: 1706.03762
PDF链接: http://arxiv.org/pdf/1706.03762v7
作者: Ashish Vaswani, Noam Shazeer, ...
摘要: ...

>>> index 1706.03762
正在索引论文 1706.03762...
✓ 索引成功！处理了 245 个文本块，耗时 18.32 秒

>>> ask transformer的核心创新是什么？
回答:
------------------------------------------------------------
Transformer的核心创新是自注意力机制（Self-Attention）...
------------------------------------------------------------

>>> exit
再见！
```

### 搜索技巧

- 关键词搜索: `search machine learning`
- 作者搜索: `search au:Vaswani`
- 分类搜索: `search cat:cs.AI`
- 组合搜索: `search transformer attention 2024`

## API文档

启动后端服务后，访问：
- Swagger UI: http://127.0.0.1:8001/docs
- ReDoc: http://127.0.0.1:8001/redoc

### 主要端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/search` | POST | 搜索论文 |
| `/api/papers/index` | POST | 索引论文 |
| `/api/papers/{arxiv_id}` | GET | 获取论文详情 |
| `/api/chat` | POST | 问答（非流式） |
| `/api/chat/stream` | GET | 问答（流式） |

## 项目结构

```
arxiv-rag-agent/
├── backend/              # 后端服务
│   ├── agents/          # LangGraph智能体
│   ├── api/             # FastAPI接口
│   ├── config/          # 配置管理
│   ├── rag/             # RAG系统
│   ├── tools/           # 工具层
│   ├── data/            # 数据存储
│   └── papers/          # PDF存储
├── cli.py               # 命令行交互界面
├── ARCHITECTURE.md      # 架构文档
└── README.md            # 本文件
```

## 配置说明

### 后端配置 (backend/.env)

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| SILICONFLOW_API_KEY | 硅基流动API密钥 | 必填 |
| LLM_MODEL | LLM模型 | Qwen/Qwen2.5-7B-Instruct |
| EMBEDDING_MODEL | Embedding模型 | BAAI/bge-large-zh-v1.5 |
| CHUNK_SIZE | 文本分块大小 | 1000 |
| API_PORT | API端口 | 8001 |

## 常见问题

### 1. 后端启动失败

确保已安装所有依赖，特别是 `arxiv` 模块：
```bash
pip install arxiv
```

### 2. ChromaDB初始化失败

检查 `backend/data/chroma_db/` 目录权限。

### 3. PDF下载失败

arXiv可能限流，系统会自动重试3次，每次间隔3秒。

### 4. 搜索无结果

确认后端服务已启动，且网络可以访问arXiv API。

## 许可证

MIT License

---

**注意**: 本项目仅用于学术研究和学习目的，请遵守arXiv的使用条款。
