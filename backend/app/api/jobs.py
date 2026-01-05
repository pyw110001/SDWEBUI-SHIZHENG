"""
任务管理 API
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models import Generation, Edit, GenerationStatus

router = APIRouter()

@router.get("/generations")
async def list_generations(
    project_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """获取生成任务列表"""
    query = db.query(Generation)
    
    if project_id:
        from app.models import Asset
        query = query.join(Asset).filter(Asset.project_id == project_id)
    
    if status:
        query = query.filter(Generation.status == status)
    
    generations = query.order_by(Generation.created_at.desc()).limit(100).all()
    
    return [{
        "id": g.id,
        "asset_id": g.asset_id,
        "generation_type": g.generation_type,
        "status": g.status,
        "prompt": g.prompt,
        "model_name": g.model_name,
        "created_at": g.created_at.isoformat() if g.created_at else None,
        "completed_at": g.completed_at.isoformat() if g.completed_at else None,
        "error_message": g.error_message,
    } for g in generations]

@router.get("/generations/{generation_id}")
async def get_generation(generation_id: int, db: Session = Depends(get_db)):
    """获取生成任务详情"""
    generation = db.query(Generation).filter(Generation.id == generation_id).first()
    if not generation:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return {
        "id": generation.id,
        "asset_id": generation.asset_id,
        "generation_type": generation.generation_type,
        "status": generation.status,
        "prompt": generation.prompt,
        "negative_prompt": generation.negative_prompt,
        "model_name": generation.model_name,
        "width": generation.width,
        "height": generation.height,
        "num_inference_steps": generation.num_inference_steps,
        "guidance_scale": generation.guidance_scale,
        "denoise_strength": generation.denoise_strength,
        "seed": generation.seed,
        "mode": generation.mode,
        "output_image_path": generation.output_image_path,
        "metadata": generation.metadata,
        "created_at": generation.created_at.isoformat() if generation.created_at else None,
        "completed_at": generation.completed_at.isoformat() if generation.completed_at else None,
        "error_message": generation.error_message,
    }

@router.get("/edits")
async def list_edits(
    asset_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """获取编辑任务列表"""
    query = db.query(Edit)
    
    if asset_id:
        query = query.filter(Edit.asset_id == asset_id)
    
    if status:
        query = query.filter(Edit.status == status)
    
    edits = query.order_by(Edit.created_at.desc()).limit(100).all()
    
    return [{
        "id": e.id,
        "asset_id": e.asset_id,
        "status": e.status,
        "prompt": e.prompt,
        "model_name": e.model_name,
        "created_at": e.created_at.isoformat() if e.created_at else None,
        "completed_at": e.completed_at.isoformat() if e.completed_at else None,
        "error_message": e.error_message,
    } for e in edits]

