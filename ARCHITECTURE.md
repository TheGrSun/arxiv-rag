# ArXiv论文检索和分析智能体 — 技术架构文档

## 项目概述

基于LangChain/LangGraph的RAG智能体系统，通过CLI界面与FastAPI后端交互，实现arXiv论文的搜索、下载、向量化索引和AI问答。

### 核心特性

- arXiv论文搜索与PDF自动下载（含限流/重试机制）
- PyMuPDF全文提取 + SmartTextSplitter学术分块
- ChromaDB向量存储（cosine距离）+ MMR多样性检索
- LangGraph编排的3条工作流（索引/问答/完整链路）
- 硅基流动API驱动的Qwen LLM和Embedding模型
- FastAPI后端提供REST接口（含SSE流式问答）
- 纯Python CLI作为交互入口

---

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                     用户层                                   │
│                  CLI (cli.py)                                │
│  search / show / index / ask 命令                            │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP (port 8001)
┌──────────────────────────▼──────────────────────────────────┐
│                  后端API层 (FastAPI)                          │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐    │
│  │ /api/search │  │ /api/papers  │  │  /api/chat       │    │
│  │   (搜索)    │  │ /index (索引)│  │  (问答/流式)     │    │
│  └─────────────┘  └──────────────┘  └─────────────────┘    │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│               LangGraph智能体引擎                            │
│                                                              │
│  indexing_graph:                                             │
│  search → download → extract → chunk → index                │
│                                                              │
│  qa_graph:                                                   │
│  retrieve → generate                                         │
│                                                              │
│  full_graph:                                                 │
│  search → download → extract → chunk → index → retrieve     │
│  → generate                                                  │
└──────────┬───────────────┬──────────────────────────────────┘
           │               │
┌──────────▼──────┐  ┌─────▼─────────────────────────────────┐
│   数据存储层     │  │          外部服务层                     │
│                 │  │                                         │
│  ChromaDB       │  │  硅基流动API (api.siliconflow.cn)       │
│  ./data/        │  │  ├─ Qwen/Qwen3.5-397B-A17B (LLM)       │
│  chroma_db/     │  │  └─ Qwen/Qwen3-Embedding-8B (Embed)    │
│                 │  │                                         │
│  PDF存储        │  │  arXiv API (export.arxiv.org)           │
│  ./papers/      │  │  论文搜索 + PDF下载                      │
│  {arxiv_id}.pdf │  │                                         │
└─────────────────┘  └─────────────────────────────────────────┘
```

---

## 技术栈

### 后端

| 组件 | 技术选型 | 版本 | 用途 |
|------|---------|------|------|
| 核心框架 | LangChain | 0.2.0+ | LLM应用框架、Document、Prompt |
| 智能体编排 | LangGraph | 0.2.0+ | StateGraph工作流编排 |
| Web框架 | FastAPI | 0.110.0+ | REST API服务 |
| ASGI服务器 | Uvicorn | 0.29.0+ | HTTP服务器 |
| LLM服务 | 硅基流动API | - | Qwen模型调用（OpenAI兼容接口） |
| 向量数据库 | ChromaDB | 0.5.0+ | 向量存储、相似度搜索、MMR检索 |
| 爬虫库 | arxiv | 2.1.0+ | arXiv官方API封装 |
| PDF处理 | PyMuPDF (fitz) | 1.24.0+ | PDF文本逐页提取 |
| 配置管理 | pydantic-settings | 2.2.0+ | .env环境变量管理 |
| 重试机制 | tenacity | 8.2.0+ | API调用指数退避重试 |
| 流式响应 | sse-starlette | 2.1.0+ | SSE流式问答输出 |
| Python版本 | Python | 3.10 | 运行时 |

---

## 项目结构

```
arxiv-rag-agent/
├── backend/                          # 后端服务（FastAPI + LangGraph）
│   ├── agents/                       # LangGraph智能体
│   │   ├── __init__.py               # 导出 AgentState, 三个编译工作流
│   │   ├── graph.py                  # StateGraph定义，编译三个工作流
│   │   ├── nodes.py                  # 7个节点函数实现
│   │   └── state.py                  # AgentState TypedDict + 工厂函数
│   ├── api/                          # FastAPI接口
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI应用，CORS，路由注册，lifespan
│   │   ├── models.py                 # 9个Pydantic请求/响应模型
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── search.py             # POST /api/search
│   │       ├── papers.py             # POST /api/papers/index, GET /api/papers/{id}
│   │       └── chat.py               # POST /api/chat, GET /api/chat/stream
│   ├── config/
│   │   ├── __init__.py               # 导出 settings, Settings
│   │   └── settings.py               # BaseSettings配置类，自动创建目录
│   ├── rag/                          # RAG核心系统
│   │   ├── __init__.py               # 导出全局实例
│   │   ├── embeddings.py             # SiliconFlowEmbeddings (OpenAIEmbeddings封装)
│   │   ├── vectorstore.py            # ChromaVectorStore (PersistentClient + LangChain)
│   │   └── text_splitter.py          # SmartTextSplitter (学术论文优化分隔符)
│   ├── tools/                        # 工具层
│   │   ├── __init__.py               # 导出全局实例
│   │   ├── arxiv_crawler.py          # ArxivCrawler：搜索/下载/元数据，含限流装饰器
│   │   └── pdf_extractor.py          # PDFExtractor：extract_text, extract_with_metadata
│   ├── data/
│   │   └── chroma_db/                # ChromaDB持久化（HNSW索引 + SQLite元数据）
│   ├── papers/                       # 下载的PDF文件（{arxiv_id}.pdf）
│   ├── .env                          # 运行时环境变量（不入git）
│   ├── .env.example                  # 环境变量模板
│   ├── pyproject.toml                # Python项目配置（hatchling构建）
│   ├── main.py                       # 占位入口（未使用）
│   └── README.md                     # 后端模块说明
│
├── cli.py                            # CLI交互界面入口（HTTP客户端）
├── scripts/
│   ├── setup.bat                     # 项目初始化脚本（创建venv+安装依赖）
│   ├── start-backend.bat             # 启动后端服务
│   └── start-frontend.bat            # 预留（前端已移除）
├── requirements.txt                  # Python依赖声明（16个包）
├── .gitignore
├── README.md                         # 用户文档
└── ARCHITECTURE.md                   # 本文档
```

---

## 核心组件设计

### 1. AgentState — 工作流状态

定义于 `backend/agents/state.py`，使用 `TypedDict` 描述整个工作流生命周期的数据流转：

```python
class AgentState(TypedDict):
    # 输入
    query: str                          # 用户搜索查询
    max_results: int                    # 最大搜索结果数
    selected_paper_id: Optional[str]    # 选中论文的ArXiv ID
    question: Optional[str]            # 用户问题

    # 索引流程中间状态
    papers: List[Dict]                  # search_node 输出
    pdf_path: Optional[str]            # download_node 输出
    extracted_text: Optional[str]      # extract_node 输出
    text_length: Optional[int]         # 文本长度
    chunks: Optional[List[str]]        # chunk_node 输出（纯文本列表）
    num_chunks: Optional[int]          # 分块数量
    documents: Optional[List[Document]] # chunk_node 输出（含元数据的Document对象）

    # 索引完成状态
    vector_ids: Optional[List[str]]    # index_node 输出
    indexed: Optional[bool]            # 是否已索引

    # 问答流程状态
    retrieved_docs: Optional[List[Document]]  # retrieve_node 输出（MMR检索，k=4）
    context: Optional[str]             # 拼接后的检索上下文

    # 输出
    answer: Optional[str]              # generate_node 生成的答案

    # 运行时状态
    error: Optional[str]               # 错误信息
    status: Optional[str]              # 节点状态标记
```

### 2. LangGraph工作流

定义于 `backend/agents/graph.py`，编译3个独立工作流：

**indexing_graph** — 论文索引链路：
```
search_node ──(无论文/错误)──→ END
     │
     └──(有论文)──→ download_node ──(失败)──→ END
                          │
                          └──(成功)──→ extract_node → chunk_node → index_node → END
```

**qa_graph** — 问答链路：
```
retrieve_node → generate_node → END
```

**full_graph** — 完整链路（搜索到问答）：
```
search_node → download_node → extract_node → chunk_node → index_node → retrieve_node → generate_node → END
```

所有工作流以 `.compile()` 编译（未启用SQLite checkpointer），模块加载时立即初始化。

### 3. 工作流节点（backend/agents/nodes.py）

| 节点函数 | 输入状态字段 | 输出状态字段 | 核心操作 |
|---------|-------------|-------------|---------|
| `search_node` | `query`, `max_results` | `papers`, `status` | 调用 `arxiv_crawler.search_papers()` |
| `download_node` | `selected_paper_id` | `pdf_path`, `status` | 调用 `arxiv_crawler.download_pdf()` |
| `extract_node` | `pdf_path` | `extracted_text`, `text_length`, `status` | 调用 `pdf_extractor.extract_text()` |
| `chunk_node` | `extracted_text`, `selected_paper_id`, `papers` | `chunks`, `num_chunks`, `documents`, `status` | 调用 `text_splitter.split_text()`，构建含元数据的 `Document` 对象 |
| `index_node` | `documents` | `vector_ids`, `indexed`, `status` | 调用 `vectorstore.add_documents()` |
| `retrieve_node` | `question`, `selected_paper_id` | `retrieved_docs`, `context`, `status` | MMR检索（k=4, fetch_k=10, λ=0.5），按 `arxiv_id` 过滤 |
| `generate_node` | `question`, `context` | `answer`, `status` | ChatOpenAI + ChatPromptTemplate → 学术问答 |

### 4. RAG系统（backend/rag/）

**SiliconFlowEmbeddings**（`embeddings.py`）
- 基于 `OpenAIEmbeddings`，复用硅基流动的OpenAI兼容接口
- 支持批量文档嵌入（`embed_documents`）和单查询嵌入（`embed_query`）
- 指数退避重试（tenacity，最多3次）

**SmartTextSplitter**（`text_splitter.py`）
- 基于 `RecursiveCharacterTextSplitter`，使用学术论文优化的分隔符层级：
  `\n\n\n` → `\n\n` → `\n` → `。` → `！` → `？` → `. ` → ` ` → ``
- 默认：`chunk_size=400`，`chunk_overlap=80`

**ChromaVectorStore**（`vectorstore.py`）
- 使用 `PersistentClient` 持久化到 `./data/chroma_db/`
- 距离函数：`cosine`
- 支持的检索模式：
  - `similarity_search(query, k)` — 标准相似度搜索
  - `similarity_search_with_score(query, k)` — 带相似度分数
  - `max_marginal_relevance_search(query, k, fetch_k, lambda_mult)` — MMR多样性检索
  - `as_retriever()` — 转为LangChain Retriever
- 支持按元数据字段过滤（`filter={"arxiv_id": ...}`）

### 5. 工具层（backend/tools/）

**ArxivCrawler**（`arxiv_crawler.py`）
- 使用 `arxiv` 库封装 arXiv API
- `search_papers(query, max_results, sort_by)` — 返回含13个字段的元数据字典列表
- `download_pdf(arxiv_id, save_dir)` — 下载PDF到 `./papers/`，指数退避重试
- `get_paper_metadata(arxiv_id)` — 按ID获取单篇元数据
- `@rate_limit` 装饰器：请求间隔默认 `3.0s`

**PDFExtractor**（`pdf_extractor.py`）
- 使用 PyMuPDF（`fitz`）逐页提取文本
- `extract_text(pdf_path)` — 返回纯文本字符串
- `extract_with_metadata(pdf_path)` — 同时返回页数、文件大小、PDF内嵌元数据

### 6. API端点设计（backend/api/）

```
GET  /                          → 版本信息
GET  /health                    → 健康检查（含ChromaDB/PDF路径状态）

POST /api/search
  Request:  {"query": str, "max_results": int(1-50, 默认10)}
  Response: {"papers": [...], "total": int, "query": str}

POST /api/papers/index
  Request:  {"arxiv_id": str}
  Response: {"status": "success", "arxiv_id": str, "chunks_indexed": int, "time_taken": float}
  流程:  元数据获取 → PDF下载 → 文本提取 → 分块 → 批量向量化（每批32个）

GET  /api/papers/{arxiv_id}
  Response: {"arxiv_id", "title", "authors", "abstract", "published",
             "pdf_path": str|null, "indexed": bool, "chunks_count": int|null}

POST /api/chat
  Request:  {"paper_id": str, "question": str}
  Response: {"answer": str, "paper_id": str, "question": str, "retrieved_chunks": int}

GET  /api/chat/stream?paper_id=&question=
  Response: SSE事件流
    event: status  → {"status": "retrieving"|"generating", "message": str}
    event: token   → {"content": char}   （按字符模拟流式输出）
    event: done    → {}
    event: error   → {"error": str}
```

### 7. CLI客户端（cli.py）

纯HTTP客户端，不直接调用后端模块，通过 `requests` 库与 `http://127.0.0.1:8001` 通信。

提供 REPL 循环，支持命令：
- `search <query>` — `POST /api/search`，展示结果列表（含摘要前150字符）
- `show <编号|arxiv_id>` — 展示完整论文详情（从上次 search 结果缓存中查找）
- `index <arxiv_id>` — `POST /api/papers/index`，超时60秒
- `ask <question>` — `POST /api/chat`，全局问答（不绑定特定论文）

---

## 数据流程

### 论文索引流程

```
用户: index 1706.03762
       ↓
ArxivCrawler.get_paper_metadata("1706.03762")  → 获取标题/作者等元数据
       ↓
ArxivCrawler.download_pdf("1706.03762")        → ./papers/1706.03762.pdf
       ↓
PDFExtractor.extract_text(pdf_path)            → 完整文本字符串（含所有页面）
       ↓
SmartTextSplitter.split_text(text)             → List[str]（chunk_size=400）
       ↓
构建 Document 对象                              → 注入元数据（arxiv_id, title, authors, ...）
       ↓
ChromaVectorStore.add_documents(docs, batch=32) → 向量化存储
       ↓
返回: {"chunks_indexed": 117, "time_taken": 4.81}
```

### RAG问答流程

```
用户: ask transformer中自注意力的作用是什么？
       ↓
SiliconFlowEmbeddings.embed_query(question)    → 查询向量
       ↓
ChromaVectorStore.max_marginal_relevance_search(
    query, k=4, fetch_k=10, lambda_mult=0.5,
    filter={"arxiv_id": paper_id}              → 4个多样性相关文档块
)
       ↓
context = "\n\n".join([doc.page_content ...])  → 拼接检索上下文
       ↓
ChatPromptTemplate + ChatOpenAI.invoke({       → 调用 Qwen LLM
    context: ...,
    question: ...
})
       ↓
返回: {"answer": "...", "retrieved_chunks": 4}
```

### 数据存储路径

| 数据类型 | 路径 | 格式 |
|---------|------|------|
| PDF文件 | `./backend/papers/{arxiv_id}.pdf` | PDF |
| ChromaDB向量数据 | `./backend/data/chroma_db/` | HNSW索引（二进制）+ SQLite元数据 |
| 临时缓存 | `./backend/data/cache/` | 目录（当前未使用） |

---

## 部署配置（Windows本地）

### 环境要求

- Windows 10/11
- Python 3.10（建议使用官方安装包，路径含 `venv\Scripts\activate`）
- 8GB+ RAM（ChromaDB内存驻留 + LLM API调用）
- 硅基流动API账号和密钥

### backend/.env 完整配置

```env
# 硅基流动API（必填）
SILICONFLOW_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1

# 模型配置
LLM_MODEL=Qwen/Qwen3.5-397B-A17B
EMBEDDING_MODEL=Qwen/Qwen3-Embedding-8B
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000

# ChromaDB配置
CHROMA_PERSIST_DIR=./data/chroma_db
CHROMA_COLLECTION_NAME=arxiv_papers

# PDF存储
PDF_STORAGE_DIR=./papers

# 文本分块
CHUNK_SIZE=400
CHUNK_OVERLAP=80

# API服务
API_HOST=127.0.0.1
API_PORT=8001
API_RELOAD=true

# 日志
LOG_LEVEL=INFO

# ArXiv爬虫
ARXIV_RATE_LIMIT_DELAY=3.0
ARXIV_MAX_RETRIES=3
ARXIV_MAX_RESULTS=50
```

### 启动命令

```bash
# 后端（在 backend/ 目录下）
venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8001 --reload

# CLI客户端（在项目根目录）
python cli.py
```

---

## 安全和性能

### 安全措施

- API密钥通过 `.env` 文件管理，`.gitignore` 排除入库
- 仅绑定本地地址（`127.0.0.1`），不暴露公网
- PDF文件仅从 arXiv 官方URL下载

### 性能数据（实测）

| 操作 | 耗时 |
|------|------|
| 论文搜索（10篇） | 3-5 秒 |
| PDF索引（典型论文117块） | ~5 秒 |
| RAG问答（检索+LLM生成） | 60-120 秒 |
| 向量检索（4块，MMR） | <1 秒 |

### 资源限制（配置参数）

- 单次搜索最大结果：50篇（`ARXIV_MAX_RESULTS`）
- 向量化批次大小：32个Document/批
- RAG检索块数：4（`k=4`，`fetch_k=10`）
- LLM最大Token：2000（`LLM_MAX_TOKENS`）

---

## 扩展性考虑

### 已规划但未实现的功能

- 集成测试套件（`backend/tests/`，依赖 `pytest` + `pytest-asyncio`）
- LangGraph SQLite Checkpointer（代码已保留，暂时注释）
- 按分类/日期过滤的搜索参数扩展（API模型已含 `filters` 字段位置）

### 未来技术升级路径

1. **数据规模扩大** — 迁移到 PostgreSQL + pgvector，或使用 Qdrant
2. **高并发** — 添加 Redis 缓存层，异步队列处理索引任务
3. **Web界面** — 可在 FastAPI 基础上接 Next.js 前端（CORS已预配置）
4. **多用户支持** — 添加 JWT 认证，ChromaDB 按用户隔离 collection
5. **批量索引** — 支持一次性索引多篇论文的队列任务

---

## 开发规范

### 提交规范（Conventional Commits）

```
feat:     添加新功能
fix:      修复Bug
refactor: 代码重构（不影响功能）
docs:     文档更新
chore:    构建/依赖/配置变更
```

### 代码规范

- Python格式化：Black（line-length=100）
- Linting：Ruff（target=py310）
- 类型检查：mypy（python_version=3.10）
- 类型注解：强制使用，所有公开函数必须有类型提示
- 文档字符串：Google风格

---

## 参考资料

- [LangChain文档](https://python.langchain.com/)
- [LangGraph文档](https://langchain-ai.github.io/langgraph/)
- [ChromaDB文档](https://docs.trychroma.com/)
- [arXiv API文档](https://info.arxiv.org/help/api/index.html)
- [硅基流动API文档](https://siliconflow.cn/docs)
- [PyMuPDF文档](https://pymupdf.readthedocs.io/)

---

**文档版本**: v2.0
**最后更新**: 2026-03-24
**维护者**: AI Assistant
