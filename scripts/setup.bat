@echo off
chcp 65001 >nul
echo ========================================
echo ArXiv RAG智能体 - 项目初始化
echo ========================================
echo.

cd /d "%~dp0.."

echo [1/5] 初始化后端环境...
cd backend

if exist "venv" (
    echo 虚拟环境已存在，跳过创建
) else (
    echo 创建Python虚拟环境...
    python -m venv venv
)

echo 激活虚拟环境...
call venv\Scripts\activate

echo 安装uv包管理器...
pip install uv -q

echo 安装后端依赖...
uv pip install -e . -q

cd ..

echo.
echo [2/5] 创建数据目录...
if not exist "backend\data\chroma_db" mkdir backend\data\chroma_db
if not exist "backend\papers" mkdir backend\papers
if not exist "backend\data\cache" mkdir backend\data\cache

echo.
echo [3/5] 检查配置文件...
if not exist "backend\.env" (
    echo 配置文件已创建: backend\.env
    echo 请确认API密钥已正确填写
) else (
    echo 配置文件已存在: backend\.env
)

echo.
echo [4/5] 初始化前端环境...
cd frontend
if exist "package.json" (
    echo 前端项目已存在，跳过初始化
) else (
    echo 前端项目将在后续步骤中创建
)
cd ..

echo.
echo [5/5] 初始化完成！
echo.
echo ========================================
echo 下一步操作:
echo 1. 确认 backend\.env 中的API密钥已正确填写
echo 2. 运行 scripts\start-backend.bat 启动后端服务
echo 3. 运行 scripts\start-frontend.bat 启动前端服务
echo ========================================
echo.
pause
