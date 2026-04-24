# ArXiv论文检索和分析智能体

基于LangChain/LangGraph的智能体系统，使用RAG技术自动爬取、索引和分析arXiv论文，提供命令行交互式问答功能。

## 功能特性

- **智能论文搜索**: 使用arXiv官方API搜索学术论文，支持关键词/作者/分类多维度检索
- **自动下载存储**: 自动下载PDF并永久本地存储
- **向量化索引**: 使用ChromaDB + Qwen Embedding进行向量化存储，支持MMR多样性检索
- **AI智能问答**: 基于RAG技术的论文内容问答，检索4个相关文本块后调用Qwen LLM生成回答
- **工作流编排**: 使用LangGraph编排完整的智能体工作流（搜索→下载→提取→分块→索引→检索→生成）
- **命令行交互**: 简洁高效的CLI交互界面

## 系统架构

```
CLI (cli.py)  ←──HTTP──→  后端API (FastAPI :8001)
                                    │
                          ┌─────────┴──────────┐
                          │   LangGraph 工作流   │
                          │  ┌───────────────┐  │
                          │  │ indexing_graph │  │
                          │  │ qa_graph       │  │
                          │  │ full_graph     │  │
                          │  └───────────────┘  │
                          └─────────┬──────────┘
                    ┌───────────────┼───────────────┐
                    │               │               │
              ChromaDB        PDF存储         硅基流动API
              向量存储      ./papers/        (Qwen模型)
           ./data/chroma_db/
```

## 技术栈

| 组件 | 技术 | 版本 |
|------|------|------|
| 智能体框架 | LangChain + LangGraph | 0.2.0+ |
| Web框架 | FastAPI + Uvicorn | 0.110.0+ |
| 向量数据库 | ChromaDB | 0.5.0+ |
| LLM服务 | 硅基流动API (Qwen3.5) | - |
| PDF处理 | PyMuPDF (fitz) | 1.24.0+ |
| arXiv爬虫 | arxiv | 2.1.0+ |
| 配置管理 | pydantic-settings | 2.2.0+ |
| Python版本 | Python | 3.10+ |

## 快速开始

### 环境要求

- Windows 10/11
- Python 3.10+
- 8GB+ RAM
- 硅基流动API密钥（[申请地址](https://siliconflow.cn)）

### 1. 安装依赖

双击运行（首次使用）：

```
scripts\setup.bat
```

脚本会自动完成：创建虚拟环境 → 安装所有依赖 → 创建数据目录。

### 2. 配置 API 密钥

编辑 `backend/.env` 文件，填写硅基流动 API 密钥：

```env
SILICONFLOW_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
```

### 3. 一键启动

```
start.bat
```

脚本会自动：在新窗口启动后端服务 → 等待后端就绪 → 在当前窗口启动 CLI。

**也可以分步启动：**

```bash
# 终端1：启动后端
scripts\start-backend.bat

# 终端2：启动 CLI
backend\venv\Scripts\python.exe cli.py
```

## 使用教程

### CLI 命令

| 命令 | 说明 | 示例 |
|------|------|------|
| `search <query>` | 搜索论文（最多10篇） | `search transformer attention` |
| `show <编号\|arxiv_id>` | 显示论文完整详情 | `show 1` 或 `show 1706.03762` |
| `index <arxiv_id>` | 下载并索引论文，成功后自动设为当前论文 | `index 1706.03762` |
| `ask <question>` | 对当前论文进行RAG问答（需先 `index`） | `ask 什么是Multi-Head Attention？` |
| `ask <arxiv_id> \| <question>` | 对指定论文进行RAG问答（无需先 `index`） | `ask 1706.03762 \| 什么是Attention？` |
| `help` | 显示帮助 | `help` |
| `exit` | 退出 | `exit` |

> **提示**：执行 `index` 成功后，命令提示符会变为 `[arxiv_id] >>> `，表示当前论文已就绪，直接 `ask` 即可。

### 完整使用流程示例

```
============================================================
ArXiv RAG 命令行交互界面
============================================================
提示: 输入 'help' 查看可用命令
✓ 后端服务已连接

>>> search attention is all you need transformer
找到 10 篇论文：

1. Attention Is All You Need
   ArXiv ID: 1706.03762
   作者: Ashish Vaswani, Noam Shazeer, Niki Parmar
   发布日期: 2017-06-12T17:57:34+00:00
   分类: cs.CL, cs.LG

>>> show 1
============================================================
标题: Attention Is All You Need
============================================================
ArXiv ID: 1706.03762
PDF链接: https://arxiv.org/pdf/1706.03762v7
作者: Ashish Vaswani, Noam Shazeer, Niki Parmar, ...
摘要: The dominant sequence transduction models are based on...

>>> index 1706.03762
正在索引论文 1706.03762...
✓ 索引成功！
  处理了 117 个文本块
  耗时 4.81 秒
  当前论文已设为: 1706.03762

# 注意：索引成功后提示符变为 [1706.03762] >>>
[1706.03762] >>> ask Transformer的Multi-Head Attention是如何工作的？
正在回答问题...
回答:
------------------------------------------------------------
Multi-Head Attention通过并行计算多个注意力头，每个头独立学习
不同子空间的注意力分布，最终拼接后通过线性变换得到输出...
------------------------------------------------------------

# 也可以不先 index，直接用 | 指定论文ID
[1706.03762] >>> ask 1706.03762 | 什么是位置编码？
正在回答问题...
使用论文: 1706.03762
...

[1706.03762] >>> exit
再见！
```

### ArXiv 搜索语法

| 搜索方式 | 示例 |
|----------|------|
| 关键词 | `search machine learning` |
| 作者 | `search au:Vaswani transformer` |
| 分类 | `search cat:cs.AI agent` |
| 组合 | `search transformer attention 2024` |
| 精确ID | `show 1706.03762`（直接查询，无需先search） |

## API 文档

启动后端服务后访问：
- **Swagger UI**: http://127.0.0.1:8001/docs
- **ReDoc**: http://127.0.0.1:8001/redoc

### 主要端点

| 端点 | 方法 | 说明 | 请求体 |
|------|------|------|--------|
| `/api/search` | POST | 搜索arXiv论文 | `{"query": str, "max_results": int}` |
| `/api/papers/index` | POST | 索引论文（下载+向量化） | `{"arxiv_id": str}` |
| `/api/papers/{arxiv_id}` | GET | 获取论文详情及索引状态 | - |
| `/api/chat` | POST | 问答（非流式） | `{"paper_id": str, "question": str}` |
| `/api/chat/stream` | GET | 问答（SSE流式） | `?paper_id=&question=` |
| `/health` | GET | 健康检查 | - |

## 项目结构

```
arxiv-rag-agent/
├── backend/                    # 后端服务
│   ├── agents/                 # LangGraph智能体工作流
│   │   ├── graph.py            # StateGraph定义（3个工作流）
│   │   ├── nodes.py            # 7个节点实现
│   │   └── state.py            # AgentState TypedDict
│   ├── api/                    # FastAPI接口层
│   │   ├── main.py             # 应用入口，CORS配置
│   │   ├── models.py           # Pydantic请求/响应模型
│   │   └── routes/             # 路由模块
│   │       ├── search.py       # /api/search
│   │       ├── papers.py       # /api/papers/*
│   │       └── chat.py         # /api/chat
│   ├── config/
│   │   └── settings.py         # 环境变量配置（pydantic-settings）
│   ├── rag/                    # RAG核心系统
│   │   ├── embeddings.py       # SiliconFlowEmbeddings封装
│   │   ├── vectorstore.py      # ChromaDB封装（含MMR搜索）
│   │   └── text_splitter.py    # SmartTextSplitter
│   ├── tools/                  # 工具层
│   │   ├── arxiv_crawler.py    # ArXivCrawler（含限流/重试）
│   │   └── pdf_extractor.py    # PDFExtractor（PyMuPDF）
│   ├── data/chroma_db/         # ChromaDB持久化数据
│   ├── papers/                 # 下载的PDF文件
│   ├── .env                    # 环境变量（不入git）
│   ├── .env.example            # 环境变量模板
│   └── pyproject.toml          # Python项目配置
├── cli.py                      # 命令行交互界面入口
├── scripts/                    # 启动脚本（Windows .bat）
├── ARCHITECTURE.md             # 技术架构文档
├── requirements.txt            # Python依赖声明
└── README.md                   # 本文件
```

## 配置说明

所有配置通过 `backend/.env` 管理：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `SILICONFLOW_API_KEY` | 硅基流动API密钥（必填） | - |
| `LLM_MODEL` | LLM模型名称 | `Qwen/Qwen3.5-397B-A17B` |
| `EMBEDDING_MODEL` | Embedding模型名称 | `Qwen/Qwen3-Embedding-8B` |
| `CHUNK_SIZE` | 文本分块大小（字符数） | `400` |
| `CHUNK_OVERLAP` | 分块重叠大小 | `80` |
| `API_PORT` | 后端服务端口 | `8001` |
| `CHROMA_PERSIST_DIR` | ChromaDB存储路径 | `./data/chroma_db` |
| `PDF_STORAGE_DIR` | PDF存储路径 | `./papers` |
| `ARXIV_RATE_LIMIT_DELAY` | arXiv请求间隔（秒） | `3.0` |
| `ARXIV_MAX_RESULTS` | 单次搜索最大结果数 | `50` |

## 常见问题

### 1. 后端启动失败 — 找不到模块

确保在 `backend` 目录下启动，并已激活虚拟环境：
```bash
cd backend
venv\Scripts\activate
python -m uvicorn api.main:app --host 127.0.0.1 --port 8001
```

### 2. ChromaDB初始化失败

检查 `backend/data/chroma_db/` 目录是否存在且有写入权限。配置加载时会自动创建此目录。

### 3. PDF下载失败 / 索引超时

arXiv可能有访问限制，系统会自动限流（默认3秒间隔）并重试3次。
CLI的索引和问答命令超时均设为120秒，可能需要稍等。

### 4. 问答响应慢

正常现象。大模型推理需要约60-120秒，请耐心等待。

### 5. ask 命令提示"请先用 index 命令索引一篇论文"

需要先执行 `index <arxiv_id>` 将论文向量化后，才能直接 `ask`。
或使用 `ask <arxiv_id> | <question>` 格式同时指定论文和问题。

## 许可证

MIT License

---

**注意**: 本项目仅用于学术研究和学习目的，请遵守arXiv的使用条款。
