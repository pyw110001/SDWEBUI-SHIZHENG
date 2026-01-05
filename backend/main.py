"""
市政 AI 生图工具 - FastAPI 后端入口
"""
import uvicorn
from app.core.config import settings
from app.core.database import init_db
from app.api.app import create_app

app = create_app()

@app.on_event("startup")
async def startup_event():
    """启动时初始化数据库和预设"""
    init_db()
    
    # 尝试加载预设（如果存在）
    try:
        from pathlib import Path
        from app.utils.preset_loader import load_presets_from_json
        
        preset_path = Path(__file__).parent.parent / "presets" / "presets.json"
        if preset_path.exists():
            load_presets_from_json(str(preset_path))
    except Exception as e:
        print(f"⚠️ 预设加载失败（可忽略）: {e}")
    
    print(f"🚀 后端服务启动成功")
    print(f"📡 API 文档: http://localhost:{settings.BACKEND_PORT}/docs")
    print(f"🔧 模型缓存目录: {settings.MODEL_CACHE_DIR}")
    print(f"💾 数据库: {settings.DATABASE_URL}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.BACKEND_PORT,
        reload=True,
        log_level="info"
    )

