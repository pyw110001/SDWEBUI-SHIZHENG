# 市政 AI 生图工具 - 离线部署指南

## 系统要求

### Windows 系统要求
- Windows 10/11 (64位)
- 至少 16GB RAM（推荐 32GB+）
- NVIDIA GPU（推荐 RTX 3060 或更高，至少 8GB 显存）
- 至少 50GB 可用磁盘空间（用于模型存储）

### 软件依赖
- Python 3.10 或 3.11
- Node.js 18+ 和 npm
- CUDA 11.8+ 和 cuDNN（用于 GPU 加速）
- Git（可选，用于克隆代码）

## 第一步：安装 Python 环境

### 1.1 下载并安装 Python
1. 访问 [Python 官网](https://www.python.org/downloads/)
2. 下载 Python 3.10 或 3.11（Windows 64位安装程序）
3. 运行安装程序，**务必勾选 "Add Python to PATH"**
4. 验证安装：
```bash
python --version
pip --version
```

### 1.2 安装 CUDA 和 PyTorch

#### 安装 CUDA Toolkit
1. 访问 [NVIDIA CUDA 下载页面](https://developer.nvidia.com/cuda-downloads)
2. 选择 Windows → x86_64 → 10/11 → exe (local)
3. 下载并安装 CUDA Toolkit 11.8 或更高版本
4. 验证安装：
```bash
nvcc --version
```

#### 安装 PyTorch（GPU 版本）
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

验证 GPU 可用性：
```python
python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0))"
```

## 第二步：安装后端依赖

### 2.1 创建虚拟环境
```bash
cd backend
python -m venv venv
venv\Scripts\activate
```

### 2.2 安装 Python 依赖
```bash
pip install -r requirements.txt
```

**注意**：如果遇到依赖冲突，可以尝试：
```bash
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

### 2.3 安装额外依赖（如果需要）
```bash
# 如果需要 ControlNet 支持
pip install controlnet-aux

# 如果需要 scipy（用于 mask 羽化）
pip install scipy
```

## 第三步：安装前端依赖

### 3.1 安装 Node.js
1. 访问 [Node.js 官网](https://nodejs.org/)
2. 下载并安装 LTS 版本（推荐 18.x 或 20.x）
3. 验证安装：
```bash
node --version
npm --version
```

### 3.2 安装前端依赖
```bash
cd frontend
npm install
```

如果遇到网络问题，可以使用国内镜像：
```bash
npm config set registry https://registry.npmmirror.com
npm install
```

## 第四步：配置环境变量

### 4.1 创建 .env 文件
在项目根目录创建 `.env` 文件（参考 `.env.example`）：

```env
# 后端配置
MODEL_CACHE_DIR=./models
DATABASE_URL=sqlite:///./data/app.db
UPLOAD_DIR=./uploads
ASSETS_DIR=./assets
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET=your-jwt-secret-change-in-production

# 模型配置
DEFAULT_MODEL=z-image-turbo
ENABLE_CPU_OFFLOAD=false
MAX_RESOLUTION=1024
MAX_CONCURRENT_JOBS=2
USE_FP16=true
USE_BF16=false

# 推理配置
DENOISE_STRENGTH_STRICT_MAX=0.4
DENOISE_STRENGTH_VISUAL_MAX=0.8
CONTROLNET_ENABLED=true

# 前端配置
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# 服务端口
BACKEND_PORT=8000
FRONTEND_PORT=3000
```

### 4.2 调整配置（根据硬件）
- **低显存（8GB）**：设置 `ENABLE_CPU_OFFLOAD=true`，`MAX_RESOLUTION=768`
- **高显存（16GB+）**：可以设置 `MAX_RESOLUTION=1536`，`MAX_CONCURRENT_JOBS=3`

## 第五步：导入模型权重

### 5.1 模型下载方式

#### 方式一：使用 Hugging Face（需要网络）
```bash
# 在 Python 中运行（首次会自动下载）
python -c "from diffusers import StableDiffusionXLImg2ImgPipeline; StableDiffusionXLImg2ImgPipeline.from_pretrained('stabilityai/stable-diffusion-xl-base-1.0', cache_dir='./models')"
```

#### 方式二：手动下载（完全离线）
1. 从 Hugging Face 下载模型文件：
   - 访问 [Hugging Face Models](https://huggingface.co/models)
   - 搜索并下载所需模型（如 `stable-diffusion-xl-base-1.0`）
   - 下载所有文件到 `./models/模型名称/` 目录

2. 模型文件结构示例：
```
models/
├── stable-diffusion-xl-base-1.0/
│   ├── model_index.json
│   ├── text_encoder/
│   ├── text_encoder_2/
│   ├── unet/
│   ├── vae/
│   └── ...
└── stable-diffusion-xl-inpainting-0.1/
    └── ...
```

### 5.2 支持的模型

#### 推荐模型配置
- **默认模型（快速）**：`runwayml/stable-diffusion-v1-5`（约 4GB）
- **高质量模型**：`stabilityai/stable-diffusion-xl-base-1.0`（约 13GB）
- **编辑专用**：`stabilityai/stable-diffusion-xl-inpainting-0.1`（约 13GB）

#### 模型选择建议
- **8GB 显存**：使用 SD 1.5 系列
- **12GB+ 显存**：可以使用 SDXL 系列
- **16GB+ 显存**：可以同时加载多个模型

### 5.3 修改模型配置
编辑 `backend/app/core/inference.py`，修改模型路径：

```python
# 示例：使用本地模型路径
pipeline = StableDiffusionXLImg2ImgPipeline.from_pretrained(
    "./models/stable-diffusion-xl-base-1.0",  # 本地路径
    torch_dtype=self.dtype,
)
```

## 第六步：初始化数据库和预设

### 6.1 初始化数据库
首次启动后端会自动创建数据库表。

### 6.2 加载预设
```bash
cd backend
venv\Scripts\activate
python -m app.utils.preset_loader
```

或者在后端启动后，通过 API 导入预设。

## 第七步：启动服务

### 方式一：使用一键启动脚本（推荐）
```bash
# Windows
start.bat

# 或 PowerShell
.\start.ps1
```

### 方式二：手动启动

#### 启动后端
```bash
cd backend
venv\Scripts\activate
python main.py
```

后端将在 `http://localhost:8000` 启动，API 文档：`http://localhost:8000/docs`

#### 启动前端
```bash
cd frontend
npm run dev
```

前端将在 `http://localhost:3000` 启动

## 第八步：验证离线部署

### 8.1 检查网络连接
1. **禁用网络**（拔掉网线或禁用 WiFi）
2. 启动服务
3. 访问 `http://localhost:3000`
4. 尝试生成一张图片

### 8.2 验证清单
- [ ] 后端服务正常启动
- [ ] 前端页面正常加载
- [ ] 可以创建项目
- [ ] 可以上传图片
- [ ] 可以生成图片（不依赖网络）
- [ ] 可以查看历史版本
- [ ] 可以进行 A/B 对比

### 8.3 常见问题排查

#### 问题 1：模型加载失败
**症状**：提示 "模型不存在" 或 "加载失败"
**解决**：
- 检查模型文件是否完整
- 检查 `MODEL_CACHE_DIR` 路径是否正确
- 查看后端日志中的详细错误信息

#### 问题 2：显存不足（CUDA Out of Memory）
**症状**：生成时提示显存不足
**解决**：
- 启用 CPU Offload：`ENABLE_CPU_OFFLOAD=true`
- 降低分辨率：`MAX_RESOLUTION=768`
- 减少并发：`MAX_CONCURRENT_JOBS=1`
- 使用更小的模型（SD 1.5 而非 SDXL）

#### 问题 3：前端无法连接后端
**症状**：前端显示 "网络错误" 或 "无法连接"
**解决**：
- 检查后端是否启动
- 检查 `NEXT_PUBLIC_API_URL` 配置
- 检查防火墙设置
- 查看浏览器控制台错误信息

#### 问题 4：生成速度慢
**症状**：生成一张图片需要很长时间
**解决**：
- 检查是否使用了 GPU（查看后端日志）
- 降低 `num_inference_steps`（如从 30 降到 20）
- 使用更快的模型（SD 1.5 而非 SDXL）
- 检查 CPU/GPU 使用率

## 第九步：生产环境部署（可选）

### 9.1 使用 Nginx 反向代理
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 9.2 使用 PM2 管理进程（Node.js）
```bash
npm install -g pm2
pm2 start npm --name "frontend" -- run start
```

### 9.3 使用 systemd 管理后端（Linux）
创建 `/etc/systemd/system/municipal-ai.service`：
```ini
[Unit]
Description=Municipal AI Image Generation Service
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/backend
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## 安全建议

1. **更改默认密钥**：修改 `.env` 中的 `SECRET_KEY` 和 `JWT_SECRET`
2. **限制访问**：如果部署在公网，使用防火墙限制访问
3. **定期备份**：备份数据库和生成的资产
4. **更新依赖**：定期更新 Python 和 Node.js 依赖

## 性能优化建议

1. **模型缓存**：首次加载模型较慢，后续会使用缓存
2. **批量处理**：可以修改代码支持批量生成
3. **异步处理**：大量任务可以使用队列系统（如 Celery）
4. **CDN 加速**：如果部署在公网，可以使用 CDN 加速静态资源

## 技术支持

如遇到问题，请检查：
1. 后端日志：`backend/logs/`（如果有）
2. 前端控制台：浏览器开发者工具
3. 系统资源：任务管理器查看 CPU/GPU/内存使用

---

**最后更新**：2024年

