"""
项目管理 API
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.core.database import get_db
from app.models import Project, Asset
from datetime import datetime

router = APIRouter()

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    metadata: Optional[dict] = {}

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    metadata: Optional[dict] = None

@router.get("/")
async def list_projects(db: Session = Depends(get_db)):
    """获取项目列表"""
    projects = db.query(Project).all()
    return [{
        "id": p.id,
        "name": p.name,
        "description": p.description,
        "metadata": p.metadata,
        "created_at": p.created_at.isoformat() if p.created_at else None,
        "updated_at": p.updated_at.isoformat() if p.updated_at else None,
    } for p in projects]

@router.post("/")
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """创建项目"""
    new_project = Project(
        name=project.name,
        description=project.description,
        metadata=project.metadata,
    )
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return {
        "id": new_project.id,
        "name": new_project.name,
        "description": new_project.description,
        "metadata": new_project.metadata,
        "created_at": new_project.created_at.isoformat() if new_project.created_at else None,
    }

@router.get("/{project_id}")
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """获取项目详情"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    assets = db.query(Asset).filter(Asset.project_id == project_id).all()
    
    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "metadata": project.metadata,
        "created_at": project.created_at.isoformat() if project.created_at else None,
        "updated_at": project.updated_at.isoformat() if project.updated_at else None,
        "assets": [{
            "id": a.id,
            "file_path": a.file_path,
            "width": a.width,
            "height": a.height,
            "metadata": a.metadata,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        } for a in assets],
    }

@router.put("/{project_id}")
async def update_project(project_id: int, project: ProjectUpdate, db: Session = Depends(get_db)):
    """更新项目"""
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    if project.name is not None:
        db_project.name = project.name
    if project.description is not None:
        db_project.description = project.description
    if project.metadata is not None:
        db_project.metadata = project.metadata
    
    db.commit()
    db.refresh(db_project)
    return {
        "id": db_project.id,
        "name": db_project.name,
        "description": db_project.description,
        "metadata": db_project.metadata,
    }

@router.delete("/{project_id}")
async def delete_project(project_id: int, db: Session = Depends(get_db)):
    """删除项目"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    db.delete(project)
    db.commit()
    return {"success": True}

