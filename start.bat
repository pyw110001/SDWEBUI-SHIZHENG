@echo off
chcp 65001 >nul
echo ====================================
echo 启动市政 AI 生图工具
echo ====================================
echo.

REM 检查 Python 环境
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10+
    pause
    exit /b 1
)

REM 检查 Node.js 环境
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Node.js，请先安装 Node.js 18+
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "backend\venv" (
    echo [提示] 创建 Python 虚拟环境...
    cd backend
    python -m venv venv
    cd ..
)

REM 激活虚拟环境并安装依赖
echo [1/4] 检查后端依赖...
cd backend
call venv\Scripts\activate.bat
if not exist "requirements_installed.flag" (
    echo 安装后端依赖（首次运行，可能需要几分钟）...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 后端依赖安装失败
        pause
        exit /b 1
    )
    echo. > requirements_installed.flag
)
cd ..

REM 检查前端依赖
echo [2/4] 检查前端依赖...
cd frontend
if not exist "node_modules" (
    echo 安装前端依赖（首次运行，可能需要几分钟）...
    call npm install
    if errorlevel 1 (
        echo [错误] 前端依赖安装失败
        pause
        exit /b 1
    )
)
cd ..

REM 检查环境变量文件
if not exist ".env" (
    echo [提示] 创建 .env 文件...
    copy .env.example .env
    echo 请编辑 .env 文件配置模型路径等设置
)

REM 创建必要目录
echo [3/4] 创建必要目录...
if not exist "backend\data" mkdir backend\data
if not exist "backend\uploads" mkdir backend\uploads
if not exist "backend\assets" mkdir backend\assets
if not exist "backend\models" mkdir backend\models

REM 启动服务
echo [4/4] 启动服务...
echo.
echo ====================================
echo 启动后端服务（端口 8000）...
echo ====================================
start "后端服务" cmd /k "cd backend && venv\Scripts\activate.bat && python main.py"

timeout /t 3 /nobreak >nul

echo ====================================
echo 启动前端服务（端口 3000）...
echo ====================================
start "前端服务" cmd /k "cd frontend && npm run dev"

echo.
echo ====================================
echo 启动完成！
echo ====================================
echo 后端 API: http://localhost:8000
echo 前端界面: http://localhost:3000
echo.
echo 按任意键关闭此窗口（服务将继续运行）...
pause >nul

