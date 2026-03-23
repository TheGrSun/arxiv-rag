@echo off
chcp 65001 >nul
echo ========================================
echo ArXiv RAG智能体 - 后端服务启动
echo ========================================
echo.

cd /d "%~dp0..\backend"

echo [1/2] 激活虚拟环境...
if not exist "venv\Scripts\activate.bat" (
    echo 错误: 虚拟环境不存在，请先运行 setup.bat
    pause
    exit /b 1
)

call venv\Scripts\activate

echo.
echo [2/2] 启动FastAPI服务...
echo 服务地址: http://127.0.0.1:8000
echo API文档: http://127.0.0.1:8000/docs
echo.
echo 按 Ctrl+C 停止服务
echo ========================================
echo.

python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
