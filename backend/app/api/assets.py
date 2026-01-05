"""
资产管理 API
"""
from fastapi import APIRouter, HTTPException, Depends, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.config import settings
from app.models import Asset, Generation, Edit, VersionEdge
import os
import json

router = APIRouter()

@router.get("/{asset_id}")
async def get_asset(asset_id: int, db: Session = Depends(get_db)):
    """获取资产详情"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="资产不存在")
    
    # 获取相关生成记录
    generations = db.query(Generation).filter(Generation.asset_id == asset_id).all()
    edits = db.query(Edit).filter(Edit.asset_id == asset_id).all()
    
    return {
        "id": asset.id,
        "project_id": asset.project_id,
        "file_path": asset.file_path,
        "file_type": asset.file_type,
        "width": asset.width,
        "height": asset.height,
        "file_size": asset.file_size,
        "metadata": asset.metadata,
        "created_at": asset.created_at.isoformat() if asset.created_at else None,
        "generations": [{
            "id": g.id,
            "generation_type": g.generation_type,
            "status": g.status,
            "prompt": g.prompt,
            "model_name": g.model_name,
            "created_at": g.created_at.isoformat() if g.created_at else None,
        } for g in generations],
        "edits": [{
            "id": e.id,
            "prompt": e.prompt,
            "status": e.status,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        } for e in edits],
    }

@router.get("/{asset_id}/image")
async def get_asset_image(asset_id: int, db: Session = Depends(get_db)):
    """获取资产图片文件"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="资产不存在")
    
    if not os.path.exists(asset.file_path):
        raise HTTPException(status_code=404, detail="文件不存在")
    
    with open(asset.file_path, "rb") as f:
        image_data = f.read()
    
    return Response(content=image_data, media_type="image/png")

@router.get("/{asset_id}/metadata")
async def get_asset_metadata(asset_id: int, db: Session = Depends(get_db)):
    """获取资产元数据（JSON）"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="资产不存在")
    
    return {
        "asset_id": asset.id,
        "project_id": asset.project_id,
        "file_path": asset.file_path,
        "width": asset.width,
        "height": asset.height,
        "file_size": asset.file_size,
        "metadata": asset.metadata,
        "created_at": asset.created_at.isoformat() if asset.created_at else None,
    }

@router.get("/{asset_id}/versions")
async def get_asset_versions(asset_id: int, db: Session = Depends(get_db)):
    """获取资产版本链"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="资产不存在")
    
    # 获取所有相关资产（同一项目）
    related_assets = db.query(Asset).filter(
        Asset.project_id == asset.project_id
    ).order_by(Asset.created_at).all()
    
    return [{
        "id": a.id,
        "file_path": a.file_path,
        "metadata": a.metadata,
        "created_at": a.created_at.isoformat() if a.created_at else None,
    } for a in related_assets]

@router.delete("/{asset_id}")
async def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    """删除资产"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="资产不存在")
    
    # 删除文件
    if os.path.exists(asset.file_path):
        os.remove(asset.file_path)
    
    db.delete(asset)
    db.commit()
    return {"success": True}

