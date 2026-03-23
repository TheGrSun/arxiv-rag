@echo off
chcp 65001 >nul
echo ========================================
echo ArXiv RAG智能体 - 前端服务启动
echo ========================================
echo.

cd /d "%~dp0..\frontend"

echo [1/2] 检查依赖...
if not exist "node_modules" (
    echo 错误: 依赖未安装
    echo 请先以管理员权限运行: npm install
    echo.
    pause
    exit /b 1
)

echo.
echo [2/2] 启动Next.js开发服务器...
echo 服务地址: http://localhost:3000
echo.
echo 按 Ctrl+C 停止服务
echo ========================================
echo.

npm run dev
