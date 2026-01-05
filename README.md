# 市政 AI 生图工具 - 完全本地部署版

## 项目简介

完全本地部署的 Web 端 AI 生图工具，专用于市政方向（道路/桥梁/立交/隧道/街景提升等）。

## 技术栈

- **前端**: Next.js 14 + TypeScript + Tailwind CSS + Konva.js
- **后端**: FastAPI + Diffusers + PyTorch
- **数据库**: SQLite
- **推理引擎**: Diffusers Pipeline（Z-Image-Turbo / SDXL / Qwen-Image）

## 核心功能

- ✅ 图生图：线稿/体块图/简笔画 → 市政效果图
- ✅ 局部微调：Mask 选区编辑，像素级精确控制
- ✅ 版本链管理：生成历史、版本对比、A/B 对比滑块
- ✅ 预设库：降低 Prompt 编写成本
- ✅ 项目管理：本地存储所有资产与元数据

## 快速开始

### 1. 环境准备

```bash
# Python 环境（推荐 Python 3.10+）
python -m venv venv
venv\Scripts\activate

# 安装后端依赖
cd backend
pip install -r requirements.txt

# Node.js 环境（推荐 Node 18+）
cd ../frontend
npm install
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并配置：

```env
# 后端配置
MODEL_CACHE_DIR=./models
DATABASE_URL=sqlite:///./data/app.db
UPLOAD_DIR=./uploads
ASSETS_DIR=./assets

# 模型配置
DEFAULT_MODEL=z-image-turbo
ENABLE_CPU_OFFLOAD=false
MAX_RESOLUTION=1024
MAX_CONCURRENT_JOBS=2

# 前端配置
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. 启动服务

**Windows 一键启动**：
```bash
start.bat
```

**手动启动**：
```bash
# 终端1：启动后端
cd backend
python main.py

# 终端2：启动前端
cd frontend
npm run dev
```

### 4. 访问应用

打开浏览器访问：http://localhost:3000

## 项目结构

```
.
├── backend/              # FastAPI 后端
│   ├── app/
│   │   ├── api/         # API 路由
│   │   ├── core/        # 核心逻辑（推理、数据库）
│   │   ├── models/      # 数据库模型
│   │   └── utils/       # 工具函数
│   ├── data/            # SQLite 数据库
│   ├── uploads/         # 上传文件
│   ├── assets/          # 生成资产
│   └── models/          # 模型权重缓存
├── frontend/            # Next.js 前端
│   ├── app/            # Next.js App Router
│   ├── components/     # React 组件
│   ├── lib/            # 工具库
│   └── public/         # 静态资源
└── presets/            # 预设库
```

## 模型部署

详见 `DEPLOYMENT.md`

## 许可证

MIT

