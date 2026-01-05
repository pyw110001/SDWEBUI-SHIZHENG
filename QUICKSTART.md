# 快速开始指南

## 5 分钟快速启动

### 前置条件检查
```bash
# 检查 Python（需要 3.10+）
python --version

# 检查 Node.js（需要 18+）
node --version

# 检查 CUDA（如果有 GPU）
nvcc --version
```

### 一键启动（推荐）

1. **克隆或下载项目**
2. **运行启动脚本**：
   ```bash
   # Windows
   start.bat
   
   # 或 PowerShell
   .\start.ps1
   ```

脚本会自动：
- 创建 Python 虚拟环境
- 安装后端依赖
- 安装前端依赖
- 创建必要目录
- 启动后端和前端服务

### 手动启动

#### 1. 后端启动
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

#### 2. 前端启动（新终端）
```bash
cd frontend
npm install
npm run dev
```

### 访问应用

- **前端界面**: http://localhost:3000
- **后端 API 文档**: http://localhost:8000/docs

### 首次使用

1. **创建项目**：点击"新建项目"，输入项目名称
2. **上传图片**：在工作台上传线稿或草图
3. **选择预设**：从右侧预设库选择市政场景（道路/桥梁/立交等）
4. **输入提示词**：描述想要的效果
5. **生成图片**：点击"生成图片"按钮

### 模型配置

首次生成会自动下载模型（需要网络）。如需离线使用：

1. 提前下载模型到 `./models/` 目录
2. 修改 `backend/app/core/inference.py` 中的模型路径
3. 详细说明见 `DEPLOYMENT.md`

### 常见问题

**Q: 启动失败，提示缺少依赖？**
A: 确保已安装所有依赖，尝试：
```bash
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

**Q: 生成图片时显存不足？**
A: 编辑 `.env` 文件：
- 设置 `ENABLE_CPU_OFFLOAD=true`
- 降低 `MAX_RESOLUTION=768`

**Q: 前端无法连接后端？**
A: 检查：
- 后端是否已启动（查看终端）
- `.env` 中的 `NEXT_PUBLIC_API_URL` 是否正确
- 防火墙是否阻止了连接

### 下一步

- 查看完整部署指南：`DEPLOYMENT.md`
- 了解预设配置：`presets/presets.json`
- 查看 API 文档：http://localhost:8000/docs

---

**提示**：首次运行可能需要较长时间下载模型和依赖，请耐心等待。

