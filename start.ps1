# PowerShell 启动脚本
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "启动市政 AI 生图工具" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 检查 Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "[✓] Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[✗] 未检测到 Python，请先安装 Python 3.10+" -ForegroundColor Red
    exit 1
}

# 检查 Node.js
try {
    $nodeVersion = node --version 2>&1
    Write-Host "[✓] Node.js: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "[✗] 未检测到 Node.js，请先安装 Node.js 18+" -ForegroundColor Red
    exit 1
}

# 创建虚拟环境
if (-not (Test-Path "backend\venv")) {
    Write-Host "[提示] 创建 Python 虚拟环境..." -ForegroundColor Yellow
    Set-Location backend
    python -m venv venv
    Set-Location ..
}

# 安装后端依赖
Write-Host "[1/4] 检查后端依赖..." -ForegroundColor Cyan
Set-Location backend
& .\venv\Scripts\Activate.ps1

if (-not (Test-Path "requirements_installed.flag")) {
    Write-Host "安装后端依赖（首次运行，可能需要几分钟）..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[错误] 后端依赖安装失败" -ForegroundColor Red
        exit 1
    }
    "" | Out-File -FilePath "requirements_installed.flag"
}
Set-Location ..

# 安装前端依赖
Write-Host "[2/4] 检查前端依赖..." -ForegroundColor Cyan
Set-Location frontend
if (-not (Test-Path "node_modules")) {
    Write-Host "安装前端依赖（首次运行，可能需要几分钟）..." -ForegroundColor Yellow
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[错误] 前端依赖安装失败" -ForegroundColor Red
        exit 1
    }
}
Set-Location ..

# 检查环境变量
if (-not (Test-Path ".env")) {
    Write-Host "[提示] 创建 .env 文件..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "请编辑 .env 文件配置模型路径等设置" -ForegroundColor Yellow
}

# 创建目录
Write-Host "[3/4] 创建必要目录..." -ForegroundColor Cyan
@("backend\data", "backend\uploads", "backend\assets", "backend\models") | ForEach-Object {
    if (-not (Test-Path $_)) {
        New-Item -ItemType Directory -Path $_ -Force | Out-Null
    }
}

# 启动服务
Write-Host "[4/4] 启动服务..." -ForegroundColor Cyan
Write-Host ""

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "启动后端服务（端口 8000）..." -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; .\venv\Scripts\Activate.ps1; python main.py"

Start-Sleep -Seconds 3

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "启动前端服务（端口 3000）..." -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev"

Write-Host ""
Write-Host "====================================" -ForegroundColor Green
Write-Host "启动完成！" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Green
Write-Host "后端 API: http://localhost:8000" -ForegroundColor Yellow
Write-Host "前端界面: http://localhost:3000" -ForegroundColor Yellow
Write-Host ""

