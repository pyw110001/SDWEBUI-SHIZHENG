# 项目结构说明

## 目录结构

```
SDWEBUI-SHIZHENG/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── api/               # API 路由
│   │   │   ├── app.py         # FastAPI 应用创建
│   │   │   ├── generate.py    # 图生图 API
│   │   │   ├── edit.py        # 局部编辑 API
│   │   │   ├── projects.py   # 项目管理 API
│   │   │   ├── assets.py      # 资产管理 API
│   │   │   ├── presets.py     # 预设管理 API
│   │   │   └── jobs.py        # 任务管理 API
│   │   ├── core/              # 核心模块
│   │   │   ├── config.py      # 配置管理
│   │   │   ├── database.py    # 数据库配置
│   │   │   └── inference.py  # 推理服务（Diffusers）
│   │   ├── models/            # 数据库模型
│   │   │   ├── user.py        # 用户模型
│   │   │   ├── project.py     # 项目模型
│   │   │   ├── asset.py       # 资产模型
│   │   │   ├── generation.py  # 生成记录模型
│   │   │   ├── edit.py        # 编辑记录模型
│   │   │   ├── version_edge.py # 版本链模型
│   │   │   ├── preset.py      # 预设模型
│   │   │   └── audit_log.py   # 审计日志模型
│   │   └── utils/             # 工具函数
│   │       ├── image_utils.py # 图片处理工具
│   │       └── preset_loader.py # 预设加载工具
│   ├── data/                  # SQLite 数据库文件
│   ├── uploads/               # 上传文件存储
│   ├── assets/                # 生成资产存储
│   ├── models/                 # 模型权重缓存
│   ├── main.py                # 后端入口
│   ├── init_presets.py        # 预设初始化脚本
│   └── requirements.txt       # Python 依赖
│
├── frontend/                   # Next.js 前端
│   ├── app/                   # Next.js App Router
│   │   ├── page.tsx           # 首页（项目列表）
│   │   ├── layout.tsx         # 根布局
│   │   ├── globals.css        # 全局样式
│   │   └── projects/          # 项目相关页面
│   │       ├── new/           # 新建项目
│   │       └── [id]/          # 项目详情页
│   ├── components/            # React 组件
│   │   ├── CanvasEditor.tsx   # 画布编辑器（Konva）
│   │   ├── PresetSelector.tsx # 预设选择器
│   │   ├── VersionHistory.tsx # 版本历史
│   │   └── ABComparison.tsx   # A/B 对比组件
│   ├── lib/                   # 工具库
│   │   ├── api.ts             # API 客户端
│   │   ├── store.ts           # Zustand 状态管理
│   │   └── utils.ts           # 工具函数
│   ├── package.json           # Node.js 依赖
│   ├── tsconfig.json          # TypeScript 配置
│   ├── tailwind.config.js     # Tailwind 配置
│   └── next.config.js         # Next.js 配置
│
├── presets/                    # 预设库
│   └── presets.json           # 市政预设配置
│
├── .env.example               # 环境变量示例
├── .gitignore                 # Git 忽略文件
├── start.bat                  # Windows 启动脚本
├── start.ps1                  # PowerShell 启动脚本
├── README.md                  # 项目说明
├── QUICKSTART.md              # 快速开始指南
├── DEPLOYMENT.md              # 部署指南
└── PROJECT_STRUCTURE.md       # 本文件
```

## 核心功能模块

### 后端（FastAPI）

#### 1. 推理服务 (`app/core/inference.py`)
- 管理 Diffusers Pipeline
- 支持多种模型（SD 1.5, SDXL, Z-Image-Turbo 等）
- 异步推理执行
- Pipeline 缓存机制
- GPU/CPU 自动选择

#### 2. API 路由
- **生成 API** (`/api/generate/img2img`): 图生图
- **编辑 API** (`/api/edit/inpaint`): 局部编辑
- **项目 API** (`/api/projects`): 项目管理
- **资产 API** (`/api/assets`): 资产管理
- **预设 API** (`/api/presets`): 预设管理
- **任务 API** (`/api/jobs`): 任务查询

#### 3. 数据库模型
- **User**: 用户（可选登录）
- **Project**: 项目
- **Asset**: 生成的图片资产
- **Generation**: 生成记录
- **Edit**: 编辑记录
- **VersionEdge**: 版本链关系
- **Preset**: 预设配置
- **AuditLog**: 审计日志

### 前端（Next.js）

#### 1. 页面路由
- `/`: 项目列表页
- `/projects/new`: 新建项目
- `/projects/[id]`: 项目详情页（工作台/历史/对比）

#### 2. 核心组件
- **CanvasEditor**: Konva 画布，支持图片上传、mask 绘制、生成/编辑
- **PresetSelector**: 预设选择器，按分类筛选
- **VersionHistory**: 版本历史展示
- **ABComparison**: A/B 对比滑块

#### 3. 状态管理
- Zustand Store: 管理项目列表、预设列表、当前项目

## 数据流

### 生成流程
1. 用户上传输入图片 → 前端 `CanvasEditor`
2. 用户输入提示词、选择预设 → 前端表单
3. 前端调用 `/api/generate/img2img` → 后端 API
4. 后端保存输入图片 → `uploads/` 目录
5. 后端调用推理服务 → `InferenceService.generate_img2img()`
6. 推理服务加载模型 → Diffusers Pipeline
7. 执行推理 → 生成输出图片
8. 后端保存输出图片 → `assets/` 目录
9. 后端保存记录 → 数据库（Asset, Generation）
10. 返回结果 → 前端显示

### 编辑流程
1. 用户在画布上绘制 mask → Konva Line
2. 用户输入编辑提示词 → 前端表单
3. 前端将 mask 转换为图片 → Canvas to Blob
4. 前端调用 `/api/edit/inpaint` → 后端 API
5. 后端保存 mask → `uploads/` 目录
6. 后端调用推理服务 → `InferenceService.generate_inpaint()`
7. 执行推理 → 生成编辑后图片
8. 后端创建新资产 → 数据库（Asset, Edit）
9. 返回结果 → 前端显示

## 配置文件

### `.env` 配置项
- **路径配置**: `MODEL_CACHE_DIR`, `UPLOAD_DIR`, `ASSETS_DIR`
- **模型配置**: `DEFAULT_MODEL`, `ENABLE_CPU_OFFLOAD`, `MAX_RESOLUTION`
- **推理配置**: `DENOISE_STRENGTH_STRICT_MAX`, `CONTROLNET_ENABLED`
- **服务配置**: `BACKEND_PORT`, `FRONTEND_PORT`

### 预设配置 (`presets/presets.json`)
- 每个预设包含：
  - `name`: 预设名称
  - `category`: 分类（road/bridge/interchange/tunnel/streetscape）
  - `prompt_template`: 提示词模板
  - `default_params`: 默认参数
  - `workflow_template`: 工作流模板

## 扩展点

### 添加新模型
1. 在 `backend/app/core/inference.py` 的 `_load_pipeline()` 中添加模型加载逻辑
2. 更新 `.env` 中的 `DEFAULT_MODEL` 选项

### 添加新预设
1. 编辑 `presets/presets.json`
2. 运行 `python backend/init_presets.py` 加载到数据库

### 添加新功能
1. 后端：在 `backend/app/api/` 创建新路由
2. 前端：在 `frontend/components/` 创建新组件
3. 数据库：在 `backend/app/models/` 创建新模型（如需要）

## 技术栈总结

- **后端**: FastAPI + SQLAlchemy + Diffusers + PyTorch
- **前端**: Next.js 14 + React + TypeScript + Tailwind CSS + Konva.js
- **数据库**: SQLite（可升级到 PostgreSQL）
- **状态管理**: Zustand
- **HTTP 客户端**: Axios

---

**最后更新**: 2024年

