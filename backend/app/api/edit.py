"""
编辑 API（局部微调）
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional
from PIL import Image
import os
from datetime import datetime
from app.core.database import get_db
from app.core.inference import inference_service
from app.core.config import settings
from app.models import Asset, Edit
from app.utils.image_utils import create_mask_from_alpha, apply_feather_to_mask
import uuid
import io

router = APIRouter()

@router.post("/inpaint")
async def edit_inpaint(
    asset_id: int = Form(...),
    base_image: UploadFile = File(...),
    mask_image: UploadFile = File(...),
    prompt: str = Form(...),
    negative_prompt: Optional[str] = Form(None),
    model_name: Optional[str] = Form(None),
    num_inference_steps: int = Form(20),
    guidance_scale: float = Form(7.5),
    strength: float = Form(0.75),
    seed: Optional[int] = Form(None),
    feather_radius: int = Form(5),
    db: Session = Depends(get_db),
):
    """局部编辑接口（Inpainting）"""
    try:
        # 验证资产
        asset = db.query(Asset).filter(Asset.id == asset_id).first()
        if not asset:
            raise HTTPException(status_code=404, detail="资产不存在")
        
        # 读取基础图片
        base_image_data = await base_image.read()
        base_img = Image.open(io.BytesIO(base_image_data))
        
        # 读取 mask
        mask_image_data = await mask_image.read()
        mask_img = Image.open(io.BytesIO(mask_image_data))
        mask_img = create_mask_from_alpha(mask_img)
        
        # 应用羽化
        if feather_radius > 0:
            mask_img = apply_feather_to_mask(mask_img, feather_radius)
        
        # 保存 mask
        mask_filename = f"{uuid.uuid4()}_mask.png"
        mask_path = os.path.join(settings.UPLOAD_DIR, mask_filename)
        os.makedirs(os.path.dirname(mask_path), exist_ok=True)
        mask_img.save(mask_path)
        
        # 创建编辑记录
        edit = Edit(
            asset_id=asset_id,
            base_image_path=asset.file_path,  # 使用原资产路径
            mask_path=mask_path,
            prompt=prompt,
            negative_prompt=negative_prompt,
            model_name=model_name or settings.DEFAULT_MODEL,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            strength=strength,
            seed=seed,
            status="processing",
            metadata={
                "feather_radius": feather_radius,
                "created_at": datetime.now().isoformat(),
            },
        )
        db.add(edit)
        db.commit()
        
        # 执行推理
        try:
            output_image = await inference_service.generate_inpaint(
                base_image=base_img,
                mask_image=mask_img,
                prompt=prompt,
                negative_prompt=negative_prompt,
                model_name=model_name,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                strength=strength,
                seed=seed,
            )
            
            # 保存输出图片
            output_filename = f"{uuid.uuid4()}_edit.png"
            output_path = os.path.join(settings.ASSETS_DIR, output_filename)
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            output_image.save(output_path)
            
            # 创建新资产（版本链）
            new_asset = Asset(
                project_id=asset.project_id,
                file_path=output_path,
                file_type="image",
                width=output_image.width,
                height=output_image.height,
                file_size=os.path.getsize(output_path),
                metadata={
                    "edit_id": edit.id,
                    "base_asset_id": asset_id,
                    "model_name": edit.model_name,
                    "prompt": prompt,
                    "params": {
                        "num_inference_steps": num_inference_steps,
                        "guidance_scale": guidance_scale,
                        "strength": strength,
                        "seed": seed,
                        "feather_radius": feather_radius,
                    },
                    "created_at": datetime.now().isoformat(),
                },
            )
            db.add(new_asset)
            
            # 更新编辑记录
            edit.status = "completed"
            edit.output_image_path = output_path
            edit.completed_at = datetime.now()
            
            db.commit()
            
            return {
                "success": True,
                "asset_id": new_asset.id,
                "edit_id": edit.id,
                "output_path": output_path,
                "metadata": new_asset.metadata,
            }
        
        except Exception as e:
            edit.status = "failed"
            edit.error_message = str(e)
            db.commit()
            raise HTTPException(status_code=500, detail=f"编辑失败: {str(e)}")
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

