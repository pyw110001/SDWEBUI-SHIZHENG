"""
应用配置
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # 基础配置
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    JWT_SECRET: str = "dev-jwt-secret-change-in-production"
    BACKEND_PORT: int = 8000
    
    # 路径配置
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    MODEL_CACHE_DIR: str = "./models"
    DATABASE_URL: str = "sqlite:///./data/app.db"
    UPLOAD_DIR: str = "./uploads"
    ASSETS_DIR: str = "./assets"
    
    # 模型配置
    DEFAULT_MODEL: str = "z-image-turbo"
    ENABLE_CPU_OFFLOAD: bool = False
    MAX_RESOLUTION: int = 1024
    MAX_CONCURRENT_JOBS: int = 2
    USE_FP16: bool = True
    USE_BF16: bool = False
    
    # 推理配置
    DENOISE_STRENGTH_STRICT_MAX: float = 0.4
    DENOISE_STRENGTH_VISUAL_MAX: float = 0.8
    CONTROLNET_ENABLED: bool = True
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

# 确保目录存在
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.ASSETS_DIR, exist_ok=True)
os.makedirs(settings.MODEL_CACHE_DIR, exist_ok=True)
os.makedirs(os.path.dirname(settings.DATABASE_URL.replace("sqlite:///", "")), exist_ok=True)

