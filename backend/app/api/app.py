"""
FastAPI 应用创建
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import generate, edit, projects, assets, presets, jobs

def create_app() -> FastAPI:
    app = FastAPI(
        title="市政 AI 生图工具 API",
        description="完全本地部署的 AI 生图工具后端",
        version="1.0.0",
    )
    
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 注册路由
    app.include_router(generate.router, prefix="/api/generate", tags=["生成"])
    app.include_router(edit.router, prefix="/api/edit", tags=["编辑"])
    app.include_router(projects.router, prefix="/api/projects", tags=["项目"])
    app.include_router(assets.router, prefix="/api/assets", tags=["资产"])
    app.include_router(presets.router, prefix="/api/presets", tags=["预设"])
    app.include_router(jobs.router, prefix="/api/jobs", tags=["任务"])
    
    @app.get("/")
    async def root():
        return {"message": "市政 AI 生图工具 API", "version": "1.0.0"}
    
    @app.get("/health")
    async def health():
        return {"status": "ok"}
    
    return app

