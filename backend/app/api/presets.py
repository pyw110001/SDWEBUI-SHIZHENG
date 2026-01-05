"""
预设管理 API
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.core.database import get_db
from app.models import Preset

router = APIRouter()

class PresetCreate(BaseModel):
    name: str
    category: str
    description: Optional[str] = None
    prompt_template: str
    negative_prompt: Optional[str] = None
    default_params: Optional[dict] = {}
    workflow_template: Optional[dict] = None
    tags: Optional[List[str]] = []

@router.get("/")
async def list_presets(category: Optional[str] = None, db: Session = Depends(get_db)):
    """获取预设列表"""
    query = db.query(Preset)
    if category:
        query = query.filter(Preset.category == category)
    
    presets = query.all()
    return [{
        "id": p.id,
        "name": p.name,
        "category": p.category,
        "description": p.description,
        "prompt_template": p.prompt_template,
        "negative_prompt": p.negative_prompt,
        "default_params": p.default_params,
        "workflow_template": p.workflow_template,
        "tags": p.tags,
        "is_system": p.is_system,
        "created_at": p.created_at.isoformat() if p.created_at else None,
    } for p in presets]

@router.get("/{preset_id}")
async def get_preset(preset_id: int, db: Session = Depends(get_db)):
    """获取预设详情"""
    preset = db.query(Preset).filter(Preset.id == preset_id).first()
    if not preset:
        raise HTTPException(status_code=404, detail="预设不存在")
    
    return {
        "id": preset.id,
        "name": preset.name,
        "category": preset.category,
        "description": preset.description,
        "prompt_template": preset.prompt_template,
        "negative_prompt": preset.negative_prompt,
        "default_params": preset.default_params,
        "workflow_template": preset.workflow_template,
        "tags": preset.tags,
        "is_system": preset.is_system,
        "created_at": preset.created_at.isoformat() if preset.created_at else None,
    }

@router.post("/")
async def create_preset(preset: PresetCreate, db: Session = Depends(get_db)):
    """创建预设"""
    new_preset = Preset(
        name=preset.name,
        category=preset.category,
        description=preset.description,
        prompt_template=preset.prompt_template,
        negative_prompt=preset.negative_prompt,
        default_params=preset.default_params or {},
        workflow_template=preset.workflow_template,
        tags=preset.tags or [],
        is_system="false",
    )
    db.add(new_preset)
    db.commit()
    db.refresh(new_preset)
    return {
        "id": new_preset.id,
        "name": new_preset.name,
        "category": new_preset.category,
    }

