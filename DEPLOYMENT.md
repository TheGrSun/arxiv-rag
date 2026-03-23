# ArXiv RAG智能体 - 部署指南

本文档提供完整的本地部署步骤（Windows系统）。

## 📋 系统要求

- Windows 10/11
- Python 3.10+
- Node.js 18+
- 8GB+ RAM
- 20GB+ 磁盘空间

## 🚀 快速部署

### 第一步：初始化项目

**以管理员权限**打开命令提示符（重要！），然后执行：

```bash
cd "E:\360MoveData\Users\Lenovo\Desktop\基于langchain和RAG的arxiv论文检索和分析智能体"
scripts\setup.bat
```

这将自动完成：
- ✅ 创建Python虚拟环境
- ✅ 安装后端依赖
- ✅ 创建数据目录
- ✅ 复制配置文件

### 第二步：安装前端依赖

由于npm权限问题，需要**以管理员权限**运行：

```bash
cd frontend
npm install
```

如果npm仍有问题，可以尝试：
```bash
# 方案1: 使用yarn
npm install -g yarn
yarn install

# 方案2: 清理npm缓存后重试
npm cache clean --force
npm install
```

### 第三步：启动服务

**启动后端**（新开一个命令提示符窗口）：
```bash
scripts\start-backend.bat
```

后端服务将在 http://127.0.0.1:8000 启动

**启动前端**（再开一个命令提示符窗口）：
```bash
scripts\start-frontend.bat
```

或者：
```bash
cd frontend
npm run dev
```

前端服务将在 http://localhost:3000 启动

## 🎯 使用指南

### 1. 访问应用

打开浏览器访问：http://localhost:3000

### 2. 搜索论文

在搜索框输入关键词，例如：
- `machine learning`
- `transformer architecture`
- `cat:cs.AI` (按分类搜索)
- `au:Hinton` (按作者搜索)

### 3. 索引论文

点击论文卡片上的"索引论文"按钮，系统将：
1. 下载PDF到 `backend/papers/`
2. 提取文本内容
3. 向量化并存储到ChromaDB
4. 耗时约10-30秒

### 4. 智能问答（开发中）

索引完成后，可以对论文内容提问。

## 🔧 配置说明

### 后端配置

文件：`backend/.env`

```env
# 硅基流动API密钥（已配置）
SILICONFLOW_API_KEY=sk-dvrbozjjkbgwxscgqkwnskbinlsnfkhcbijyvqbtstkjfowz

# 模型配置
LLM_MODEL=Qwen/Qwen2.5-7B-Instruct
EMBEDDING_MODEL=BAAI/bge-large-zh-v1.5

# 文本分块配置
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# API端口
API_PORT=8000
```

### 前端配置

文件：`frontend/.env.local`

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

## 📊 API文档

后端启动后，访问：
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### 主要API端点

```bash
# 搜索论文
POST http://127.0.0.1:8000/api/search
Content-Type: application/json
{
  "query": "machine learning",
  "max_results": 10
}

# 索引论文
POST http://127.0.0.1:8000/api/papers/index
Content-Type: application/json
{
  "arxiv_id": "2301.12345"
}

# 获取论文详情
GET http://127.0.0.1:8000/api/papers/2301.12345

# 问答（非流式）
POST http://127.0.0.1:8000/api/chat
Content-Type: application/json
{
  "paper_id": "2301.12345",
  "question": "这篇论文的主要贡献是什么？"
}

# 问答（流式）
GET http://127.0.0.1:8000/api/chat/stream?paper_id=2301.12345&question=论文的创新点
```

## 🐛 常见问题

### 1. npm权限错误

**问题**：`EPERM: operation not permitted`

**解决方案**：
1. 以管理员权限运行命令提示符
2. 或者关闭杀毒软件后重试
3. 或者使用yarn代替npm

### 2. Python虚拟环境激活失败

**问题**：`无法加载文件 venv\Scripts\Activate.ps1`

**解决方案**：
```powershell
# 以管理员权限运行PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 3. ChromaDB初始化失败

**问题**：`Permission denied: backend/data/chroma_db`

**解决方案**：
1. 检查目录权限
2. 手动创建目录：`mkdir backend\data\chroma_db`

### 4. 后端启动失败

**问题**：`ModuleNotFoundError: No module named 'xxx'`

**解决方案**：
```bash
cd backend
venv\Scripts\activate
uv pip install -e .
```

### 5. 前端无法连接后端

**问题**：`Failed to fetch`

**解决方案**：
1. 确认后端服务已启动（http://127.0.0.1:8000）
2. 检查防火墙设置
3. 确认 `frontend/.env.local` 中的API地址正确

### 6. PDF下载失败

**问题**：`Download failed after 3 retries`

**解决方案**：
1. 检查网络连接
2. arXiv可能限流，等待几分钟后重试
3. 系统会自动重试3次，每次间隔递增

## 📁 数据存储位置

- **PDF文件**: `backend/papers/`
- **向量数据库**: `backend/data/chroma_db/`
- **状态数据**: `backend/data/state.db`
- **日志**: 控制台输出

## 🔒 安全注意事项

1. **API密钥保护**：
   - `.env` 文件已添加到 `.gitignore`
   - 不要将API密钥提交到公共仓库

2. **本地部署**：
   - 服务仅监听本地地址（127.0.0.1）
   - 不对外网开放

3. **数据隐私**：
   - 所有数据存储在本地
   - 不上传到云端

## 📈 性能优化建议

### 小规模使用（<1000篇论文）

当前配置已优化，无需调整。

### 大规模使用（>1000篇论文）

如需处理更多论文，建议：

1. **增加内存**：
   ```env
   # backend/.env
   CHUNK_SIZE=500  # 减小分块大小
   ```

2. **使用更强的Embedding模型**：
   ```env
   EMBEDDING_MODEL=Qwen/Qwen3-Embedding-8B
   ```

3. **调整检索参数**：
   修改 `backend/agents/nodes.py` 中的 `retrieve_node`：
   ```python
   retrieved_docs = vectorstore.max_marginal_relevance_search(
       query=question,
       k=6,  # 增加检索数量
       fetch_k=20,
   )
   ```

## 🧪 测试指南

### 测试后端API

```bash
# 健康检查
curl http://127.0.0.1:8000/health

# 搜索测试
curl -X POST http://127.0.0.1:8000/api/search \
  -H "Content-Type: application/json" \
  -d "{\"query\":\"machine learning\",\"max_results\":5}"
```

### 测试前端

1. 访问 http://localhost:3000
2. 输入关键词搜索
3. 查看论文列表是否正常显示

## 📚 进一步开发

### 添加新功能

1. **后端**：在 `backend/api/routes/` 添加新路由
2. **前端**：在 `frontend/app/` 添加新页面

### 自定义配置

- **修改模型**：编辑 `backend/.env` 中的模型配置
- **调整UI**：修改 `frontend/app/globals.css` 和 `tailwind.config.js`

## 🤝 获取帮助

如遇问题：
1. 查看日志输出
2. 访问API文档：http://127.0.0.1:8000/docs
3. 检查配置文件是否正确

## 📄 许可证

MIT License

---

**部署完成后，你将拥有一个完全本地运行的ArXiv论文检索和分析智能体系统！**
