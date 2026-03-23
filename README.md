# ArXiv论文检索和分析智能体

基于LangChain/LangGraph的智能体系统，使用RAG技术自动爬取、索引和分析arXiv论文，提供智能问答功能。

## 🌟 功能特性

- 🔍 **智能论文搜索**: 使用arXiv官方API搜索学术论文
- 📥 **自动下载存储**: 自动下载PDF并永久本地存储
- 🧠 **向量化索引**: 使用ChromaDB + Qwen Embedding进行向量化存储
- 💬 **AI智能问答**: 基于RAG技术的论文内容问答
- 🔄 **工作流编排**: 使用LangGraph编排复杂的智能体工作流
- 🌐 **现代化界面**: Next.js + shadcn/ui构建的美观前端

## 🏗️ 系统架构

```
前端 (Next.js) ←→ 后端API (FastAPI) ←→ LangGraph智能体
                                          ↓
                                    ┌─────┴─────┐
                                    │           │
                              ChromaDB    硅基流动API
                              向量存储    (Qwen模型)
```

## 🛠️ 技术栈

### 后端
- LangChain 0.2.0+ / LangGraph 0.2.0+
- FastAPI 0.110.0+
- ChromaDB 0.5.0+
- 硅基流动API (Qwen模型)
- PyMuPDF (PDF处理)

### 前端
- Next.js 14+ (App Router)
- TypeScript 5+
- shadcn/ui + Tailwind CSS
- Zustand + TanStack Query

## 🚀 快速开始

### 环境要求

- Windows 10/11
- Python 3.10+
- Node.js 18+
- 8GB+ RAM
- 20GB+ 磁盘空间

### 1. 克隆项目

```bash
cd "E:\360MoveData\Users\Lenovo\Desktop\基于langchain和RAG的arxiv论文检索和分析智能体"
```

### 2. 运行初始化脚本

```bash
scripts\setup.bat
```

这将自动完成：
- 创建Python虚拟环境
- 安装后端依赖
- 创建必要的数据目录
- 复制配置文件模板

### 3. 配置API密钥

编辑 `backend\.env` 文件，确认API密钥已正确填写：

```env
SILICONFLOW_API_KEY=sk-dvrbozjjkbgwxscgqkwnskbinlsnfkhcbijyvqbtstkjfowz
```

### 4. 启动服务

**启动后端**:
```bash
scripts\start-backend.bat
```

后端服务将在 http://127.0.0.1:8000 启动

**启动前端** (待实现):
```bash
scripts\start-frontend.bat
```

前端服务将在 http://localhost:3000 启动

## 📖 使用指南

### 1. 搜索论文

访问前端界面，输入关键词搜索arXiv论文：
- 支持关键词搜索
- 支持作者搜索 (au:作者名)
- 支持分类搜索 (cat:cs.AI)

### 2. 索引论文

选择感兴趣的论文，点击"索引"按钮：
- 自动下载PDF
- 提取文本内容
- 向量化并存储到ChromaDB

### 3. 智能问答

在论文详情页提问：
- 支持流式输出
- 基于论文内容回答
- 提供引用来源

## 📁 项目结构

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
├── frontend/            # 前端应用 (待实现)
├── scripts/             # 启动脚本
├── docs/                # 文档
├── ARCHITECTURE.md      # 架构文档
└── README.md           # 本文件
```

## 🔧 配置说明

### 后端配置 (backend/.env)

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| SILICONFLOW_API_KEY | 硅基流动API密钥 | 必填 |
| LLM_MODEL | LLM模型 | Qwen/Qwen2.5-7B-Instruct |
| EMBEDDING_MODEL | Embedding模型 | BAAI/bge-large-zh-v1.5 |
| CHUNK_SIZE | 文本分块大小 | 1000 |
| API_PORT | API端口 | 8000 |

## 📊 API文档

启动后端服务后，访问：
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### 主要端点

- `POST /api/search` - 搜索论文
- `POST /api/papers/index` - 索引论文
- `GET /api/papers/{arxiv_id}` - 获取论文详情
- `POST /api/chat` - 问答（非流式）
- `GET /api/chat/stream` - 问答（流式）

## 🧪 测试

```bash
cd backend
pytest tests/
```

## 📝 开发规范

- Git提交遵循 Conventional Commits 规范
- Python代码使用 Black + Ruff 格式化
- TypeScript代码使用 ESLint + Prettier 格式化

## 🐛 常见问题

### 1. 虚拟环境激活失败

确保使用管理员权限运行，或修改PowerShell执行策略：
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 2. ChromaDB初始化失败

检查 `backend/data/chroma_db/` 目录权限。

### 3. PDF下载失败

arXiv可能限流，系统会自动重试3次，每次间隔3秒。

## 📚 文档

- [架构设计文档](ARCHITECTURE.md)
- [后端开发文档](backend/README.md)
- [API文档](http://127.0.0.1:8000/docs)

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 👨‍💻 作者

AI Assistant

---

**注意**: 本项目仅用于学术研究和学习目的，请遵守arXiv的使用条款。
