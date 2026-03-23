# ArXiv论文检索和分析智能体 - 技术方案文档

## 📋 项目概述

基于LangChain/LangGraph的智能体系统，使用RAG技术自动爬取、索引和分析arXiv论文，提供智能问答功能。

### 核心特性
- 🔍 智能论文搜索和爬取（arXiv API）
- 📚 向量化存储和检索（ChromaDB + Qwen Embedding）
- 🤖 AI驱动的论文分析和问答（Qwen3.5-397B）
- 💾 PDF永久存储和文本提取
- 🌐 现代化Web界面（Next.js + shadcn/ui）
- 🏠 完全本地部署（Windows环境）

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                   前端 (Next.js 14)                          │
│  localhost:3000                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  搜索页面    │  │  论文详情    │  │  AI问答      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/SSE
┌────────────────────────▼────────────────────────────────────┐
│                   后端API (FastAPI)                          │
│  localhost:8000                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  /api/search │  │  /api/chat   │  │  /api/papers │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│              LangGraph智能体引擎                             │
│  ┌────────────────────────────────────────────────────┐     │
│  │  StateGraph: 搜索 → 爬取 → 索引 → 分析 → 问答     │     │
│  └────────────────────────────────────────────────────┘     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ ArXiv爬虫    │  │ PDF提取      │  │ RAG检索      │      │
│  │ (MCP Tool)   │  │ (PyMuPDF)    │  │ (ChromaDB)   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                   数据存储层                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  ChromaDB    │  │  PDF存储     │  │  SQLite      │      │
│  │  ./data/     │  │  ./papers/   │  │  ./data/     │      │
│  │  chroma_db/  │  │              │  │  state.db    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                   外部服务                                   │
│  ┌──────────────────────────────────────────────────┐       │
│  │  硅基流动API (api.siliconflow.cn)               │       │
│  │  - Qwen/Qwen3.5-397B-A17B (LLM)                 │       │
│  │  - Qwen/Qwen3-Embedding-8B (Embedding)          │       │
│  └──────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

## 🛠️ 技术栈详细说明

### 后端技术栈

| 组件 | 技术选型 | 版本 | 用途 |
|------|---------|------|------|
| 核心框架 | LangChain | 0.2.0+ | LLM应用框架 |
| 智能体编排 | LangGraph | 0.2.0+ | 状态图工作流 |
| Web框架 | FastAPI | 0.110.0+ | REST API服务 |
| LLM服务 | 硅基流动API | - | Qwen模型调用 |
| 向量数据库 | ChromaDB | 0.5.0+ | 向量存储和检索 |
| 爬虫库 | arxiv | 2.1.0+ | arXiv官方API |
| PDF处理 | PyMuPDF (fitz) | 1.24.0+ | PDF文本提取 |
| MCP | mcp | 1.0.0+ | 工具协议 |
| 状态持久化 | SQLite | 内置 | LangGraph状态 |
| 包管理 | uv | 最新 | Python依赖管理 |

### 前端技术栈

| 组件 | 技术选型 | 版本 | 用途 |
|------|---------|------|------|
| 框架 | Next.js | 14+ | React框架 |
| 语言 | TypeScript | 5+ | 类型安全 |
| UI组件 | shadcn/ui | 最新 | 组件库 |
| 样式 | Tailwind CSS | 3+ | CSS框架 |
| 状态管理 | Zustand | 4+ | UI状态 |
| 数据获取 | TanStack Query | 5+ | 服务端状态 |
| 图标 | Lucide React | 最新 | 图标库 |
| 动画 | Framer Motion | 11+ | 动画库 |
| Markdown | react-markdown | 9+ | 内容渲染 |
| PDF预览 | react-pdf | 7+ | PDF查看器 |
| 包管理 | pnpm | 最新 | 依赖管理 |

## 📁 项目结构

```
arxiv-rag-agent/
├── backend/                          # 后端服务
│   ├── agents/                       # LangGraph智能体
│   │   ├── __init__.py
│   │   ├── graph.py                  # StateGraph定义
│   │   ├── nodes.py                  # 节点实现
│   │   └── state.py                  # 状态Schema
│   ├── tools/                        # 工具层
│   │   ├── __init__.py
│   │   ├── arxiv_crawler.py          # arXiv爬虫
│   │   ├── pdf_extractor.py          # PDF文本提取
│   │   └── mcp_server.py             # MCP服务器
│   ├── rag/                          # RAG系统
│   │   ├── __init__.py
│   │   ├── embeddings.py             # Qwen Embedding封装
│   │   ├── vectorstore.py            # ChromaDB封装
│   │   ├── retriever.py              # 检索器
│   │   └── text_splitter.py          # 文本分块
│   ├── api/                          # FastAPI接口
│   │   ├── __init__.py
│   │   ├── main.py                   # 主应用
│   │   ├── routes/                   # 路由
│   │   │   ├── search.py
│   │   │   ├── papers.py
│   │   │   └── chat.py
│   │   └── models.py                 # Pydantic模型
│   ├── config/                       # 配置
│   │   ├── __init__.py
│   │   └── settings.py               # 配置管理
│   ├── data/                         # 数据目录
│   │   ├── chroma_db/                # ChromaDB存储
│   │   ├── state.db                  # SQLite状态
│   │   └── cache/                    # 缓存
│   ├── papers/                       # PDF存储
│   │   └── [arxiv_id].pdf
│   ├── tests/                        # 测试
│   ├── pyproject.toml                # Python项目配置
│   ├── .env                          # 环境变量
│   └── README.md
│
├── frontend/                         # 前端应用
│   ├── app/                          # Next.js App Router
│   │   ├── (main)/
│   │   │   ├── page.tsx              # 搜索主页
│   │   │   ├── papers/
│   │   │   │   └── [id]/
│   │   │   │       ├── page.tsx      # 论文详情
│   │   │   │       └── chat/
│   │   │   │           └── page.tsx  # 问答页面
│   │   │   └── layout.tsx
│   │   ├── api/                      # API Routes (可选)
│   │   ├── layout.tsx
│   │   └── globals.css
│   ├── components/                   # React组件
│   │   ├── ui/                       # shadcn组件
│   │   ├── papers/                   # 论文组件
│   │   │   ├── PaperCard.tsx
│   │   │   ├── PaperList.tsx
│   │   │   └── PaperViewer.tsx
│   │   ├── chat/                     # 聊天组件
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── MessageBubble.tsx
│   │   │   └── StreamingText.tsx
│   │   └── layout/                   # 布局组件
│   │       ├── Header.tsx
│   │       └── Sidebar.tsx
│   ├── lib/                          # 工具库
│   │   ├── api.ts                    # API客户端
│   │   ├── stream.ts                 # SSE工具
│   │   └── utils.ts
│   ├── stores/                       # Zustand stores
│   │   ├── useSearchStore.ts
│   │   └── useChatStore.ts
│   ├── hooks/                        # 自定义hooks
│   │   ├── usePapers.ts
│   │   └── useStreamingChat.ts
│   ├── types/                        # TypeScript类型
│   │   └── index.ts
│   ├── public/                       # 静态资源
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   ├── next.config.js
│   └── README.md
│
├── docs/                             # 文档
│   ├── DEPLOYMENT.md                 # 部署指南
│   ├── API.md                        # API文档
│   └── DEVELOPMENT.md                # 开发指南
│
├── scripts/                          # 脚本
│   ├── start-backend.bat             # 启动后端 (Windows)
│   ├── start-frontend.bat            # 启动前端 (Windows)
│   ├── setup.bat                     # 初始化脚本
│   └── test.bat                      # 测试脚本
│
├── .gitignore
├── README.md                         # 项目说明
└── ARCHITECTURE.md                   # 本文档
```

## 🔧 核心组件设计

### 1. LangGraph智能体工作流

```python
# StateGraph定义
class AgentState(TypedDict):
    query: str                    # 用户查询
    papers: List[Dict]            # 搜索到的论文
    selected_paper_id: str        # 选中的论文ID
    pdf_path: str                 # PDF文件路径
    extracted_text: str           # 提取的文本
    chunks: List[str]             # 文本分块
    vector_ids: List[str]         # 向量ID
    question: str                 # 用户问题
    retrieved_docs: List[Document] # 检索到的文档
    answer: str                   # 最终答案
    error: Optional[str]          # 错误信息

# 工作流节点
1. search_node: 搜索arXiv论文
2. crawl_node: 下载PDF和提取元数据
3. extract_node: 提取PDF文本
4. chunk_node: 文本分块
5. index_node: 向量化并存储到ChromaDB
6. retrieve_node: 根据问题检索相关文档
7. generate_node: 生成答案
```

### 2. RAG检索流程

```
用户问题
    ↓
[Embedding] → 查询向量
    ↓
[ChromaDB检索] → Top-K相似文档
    ↓
[重排序] → MMR/混合检索
    ↓
[上下文构建] → Prompt + 检索文档
    ↓
[LLM生成] → 流式输出答案
    ↓
用户界面
```

### 3. MCP工具封装

```python
# ArXiv爬虫作为MCP Tool
@mcp_tool
def search_arxiv(query: str, max_results: int = 10) -> List[Dict]:
    """搜索arXiv论文"""
    pass

@mcp_tool
def download_paper(arxiv_id: str) -> str:
    """下载论文PDF"""
    pass

@mcp_tool
def extract_pdf_text(pdf_path: str) -> str:
    """提取PDF文本"""
    pass
```

### 4. API端点设计

```yaml
# 搜索论文
POST /api/search
Request:
  {
    "query": "transformer architecture",
    "max_results": 10,
    "filters": {
      "category": "cs.AI",
      "date_from": "2023-01-01"
    }
  }
Response:
  {
    "papers": [
      {
        "arxiv_id": "2301.12345",
        "title": "...",
        "authors": ["..."],
        "abstract": "...",
        "published": "2023-01-15",
        "pdf_url": "...",
        "indexed": false
      }
    ],
    "total": 10
  }

# 索引论文
POST /api/papers/{arxiv_id}/index
Response:
  {
    "status": "success",
    "chunks_indexed": 45,
    "time_taken": 12.5
  }

# 问答（流式）
GET /api/chat/stream?paper_id={arxiv_id}&question={question}
Response: (SSE)
  data: {"type": "token", "content": "根据"}
  data: {"type": "token", "content": "论文"}
  data: {"type": "token", "content": "内容"}
  ...
  data: {"type": "done"}

# 获取论文详情
GET /api/papers/{arxiv_id}
Response:
  {
    "arxiv_id": "2301.12345",
    "title": "...",
    "authors": ["..."],
    "abstract": "...",
    "pdf_path": "./papers/2301.12345.pdf",
    "indexed": true,
    "chunks_count": 45,
    "created_at": "2024-03-23T10:00:00Z"
  }
```

## 🚀 部署配置（Windows本地）

### 环境要求

- Windows 10/11
- Python 3.10+
- Node.js 18+
- 8GB+ RAM
- 20GB+ 磁盘空间（用于PDF存储）

### 配置文件

#### backend/.env
```env
# 硅基流动API
SILICONFLOW_API_KEY=sk-dvrbozjjkbgwxscgqkwnskbinlsnfkhcbijyvqbtstkjfowz
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1

# 模型配置
LLM_MODEL=Qwen/Qwen3.5-397B-A17B
EMBEDDING_MODEL=Qwen/Qwen3-Embedding-8B

# ChromaDB配置
CHROMA_PERSIST_DIR=./data/chroma_db
CHROMA_COLLECTION_NAME=arxiv_papers

# PDF存储
PDF_STORAGE_DIR=./papers

# 文本分块配置
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# API配置
API_HOST=127.0.0.1
API_PORT=8000

# 日志级别
LOG_LEVEL=INFO
```

#### frontend/.env.local
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 启动脚本

#### scripts/setup.bat
```batch
@echo off
echo ========================================
echo ArXiv RAG Agent - 初始化脚本
echo ========================================

echo.
echo [1/4] 初始化后端...
cd backend
python -m venv venv
call venv\Scripts\activate
pip install uv
uv pip install -r requirements.txt
cd ..

echo.
echo [2/4] 初始化前端...
cd frontend
call pnpm install
cd ..

echo.
echo [3/4] 创建数据目录...
mkdir backend\data\chroma_db 2>nul
mkdir backend\papers 2>nul
mkdir backend\data\cache 2>nul

echo.
echo [4/4] 复制配置文件...
copy backend\.env.example backend\.env
copy frontend\.env.example frontend\.env.local

echo.
echo ========================================
echo 初始化完成！
echo 请编辑 backend\.env 填入API密钥
echo ========================================
pause
```

#### scripts/start-backend.bat
```batch
@echo off
cd backend
call venv\Scripts\activate
uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

#### scripts/start-frontend.bat
```batch
@echo off
cd frontend
pnpm dev
```

## 📊 数据流程

### 1. 论文索引流程
```
用户输入查询 → ArXiv API搜索 → 下载PDF → 提取文本
→ 文本分块 → Embedding → ChromaDB存储 → 完成
```

### 2. 问答流程
```
用户提问 → Embedding查询向量 → ChromaDB检索
→ 重排序 → 构建Prompt → LLM生成 → 流式返回
```

### 3. 数据存储
```
- PDF文件: ./backend/papers/{arxiv_id}.pdf
- 向量数据: ./backend/data/chroma_db/
- 状态数据: ./backend/data/state.db
- 缓存数据: ./backend/data/cache/
```

## 🔒 安全和性能

### 安全措施
- API密钥通过环境变量管理
- 本地部署，无公网暴露
- PDF文件本地存储，无外部依赖

### 性能优化
- ChromaDB本地持久化，快速检索
- PDF文本提取结果缓存
- 小规模数据（<1000篇），无需分布式
- 异步API调用，提升响应速度

### 资源限制
- 最大论文数: 1000篇
- 单次搜索结果: 50篇
- 并发请求: 10个
- PDF最大大小: 50MB

## 📈 扩展性考虑

### 未来可扩展功能
1. 多用户支持（添加用户认证）
2. 论文收藏和标注
3. 批量导入论文
4. 自定义Embedding模型
5. 论文引用关系图谱
6. 导出分析报告
7. 定时自动爬取最新论文

### 技术升级路径
1. 数据规模扩大 → 迁移到PostgreSQL + pgvector
2. 高并发需求 → 添加Redis缓存层
3. 分布式部署 → Docker + Kubernetes
4. 云端部署 → 迁移到云服务器

## 🧪 测试策略

### 单元测试
- RAG组件测试（Embedding、检索）
- 工具函数测试（PDF提取、文本分块）
- API端点测试

### 集成测试
- 完整工作流测试（搜索→索引→问答）
- 流式输出测试
- 错误处理测试

### 性能测试
- 向量检索性能（<100ms）
- PDF提取速度（<5s/篇）
- 端到端响应时间（<30s）

## 📝 开发规范

### Git提交规范（Conventional Commits）
```
feat: 添加论文搜索功能
fix: 修复PDF下载失败问题
docs: 更新API文档
refactor: 重构RAG检索逻辑
test: 添加单元测试
chore: 更新依赖版本
```

### 代码规范
- Python: Black + Ruff
- TypeScript: ESLint + Prettier
- 类型注解: 强制使用
- 文档字符串: Google风格

## 🎯 里程碑

### Milestone 1: 核心功能（2周）
- [x] 项目初始化
- [ ] RAG系统搭建
- [ ] ArXiv爬虫实现
- [ ] LangGraph智能体
- [ ] FastAPI接口

### Milestone 2: 前端界面（1周）
- [ ] Next.js项目搭建
- [ ] 搜索页面
- [ ] 论文详情页
- [ ] 问答界面

### Milestone 3: 集成测试（1周）
- [ ] 端到端测试
- [ ] 性能优化
- [ ] 文档完善
- [ ] 部署脚本

## 📚 参考资料

- [LangChain文档](https://python.langchain.com/)
- [LangGraph文档](https://langchain-ai.github.io/langgraph/)
- [ChromaDB文档](https://docs.trychroma.com/)
- [arXiv API文档](https://info.arxiv.org/help/api/index.html)
- [硅基流动API文档](https://siliconflow.cn/docs)
- [Next.js文档](https://nextjs.org/docs)
- [shadcn/ui文档](https://ui.shadcn.com/)

---

**文档版本**: v1.0
**最后更新**: 2026-03-23
**维护者**: AI Assistant
