"""
生成 API（图生图）
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional
from PIL import Image
import os
import io
import uuid
from datetime import datetime
from app.core.database import get_db
from app.core.inference import inference_service
from app.core.config import settings
from app.models import Project, Asset, Generation, GenerationStatus
from app.utils.image_utils import resize_image

router = APIRouter()

@router.post("/img2img")
async def generate_img2img(
    project_id: int = Form(...),
    input_image: UploadFile = File(...),
    prompt: str = Form(...),
    negative_prompt: Optional[str] = Form(None),
    style_reference: Optional[UploadFile] = File(None),
    model_name: Optional[str] = Form(None),
    width: int = Form(1024),
    height: int = Form(1024),
    num_inference_steps: int = Form(20),
    guidance_scale: float = Form(7.5),
    denoise_strength: float = Form(0.75),
    seed: Optional[int] = Form(None),
    mode: str = Form("visual_first"),  # strict_layout or visual_first
    db: Session = Depends(get_db),
):
    """图生图接口"""
    try:
        # 验证项目
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        # 保存输入图片
        input_image_data = await input_image.read()
        input_img = Image.open(io.BytesIO(input_image_data))
        input_img = resize_image(input_img, settings.MAX_RESOLUTION)
        
        input_filename = f"{uuid.uuid4()}_{input_image.filename}"
        input_path = os.path.join(settings.UPLOAD_DIR, input_filename)
        os.makedirs(os.path.dirname(input_path), exist_ok=True)
        input_img.save(input_path)
        
        # 保存风格参考图（如果有）
        style_path = None
        if style_reference:
            style_data = await style_reference.read()
            style_img = Image.open(io.BytesIO(style_data))
            style_filename = f"{uuid.uuid4()}_{style_reference.filename}"
            style_path = os.path.join(settings.UPLOAD_DIR, style_filename)
            style_img.save(style_path)
        
        # 创建资产记录
        asset = Asset(
            project_id=project_id,
            file_path="",  # 稍后更新
            file_type="image",
            width=input_img.width,
            height=input_img.height,
            metadata={},
        )
        db.add(asset)
        db.flush()
        
        # 创建生成记录
        generation = Generation(
            asset_id=asset.id,
            generation_type="img2img",
            status=GenerationStatus.PROCESSING.value,
            prompt=prompt,
            negative_prompt=negative_prompt,
            input_image_path=input_path,
            style_reference_path=style_path,
            model_name=model_name or settings.DEFAULT_MODEL,
            width=width,
            height=height,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            denoise_strength=denoise_strength,
            seed=seed,
            mode=mode,
            metadata={
                "input_filename": input_image.filename,
                "created_at": datetime.now().isoformat(),
            },
        )
        db.add(generation)
        db.commit()
        
        # 执行推理
        try:
            output_image = await inference_service.generate_img2img(
                input_image=input_img,
                prompt=prompt,
                negative_prompt=negative_prompt,
                model_name=model_name,
                width=width,
                height=height,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                denoise_strength=denoise_strength,
                seed=seed,
                mode=mode,
            )
            
            # 保存输出图片
            output_filename = f"{uuid.uuid4()}.png"
            output_path = os.path.join(settings.ASSETS_DIR, output_filename)
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            output_image.save(output_path)
            
            # 更新记录
            asset.file_path = output_path
            asset.width = output_image.width
            asset.height = output_image.height
            asset.file_size = os.path.getsize(output_path)
            asset.metadata = {
                "generation_id": generation.id,
                "model_name": generation.model_name,
                "prompt": prompt,
                "params": {
                    "width": width,
                    "height": height,
                    "num_inference_steps": num_inference_steps,
                    "guidance_scale": guidance_scale,
                    "denoise_strength": denoise_strength,
                    "seed": seed,
                    "mode": mode,
                },
                "created_at": datetime.now().isoformat(),
            }
            
            generation.status = GenerationStatus.COMPLETED.value
            generation.output_image_path = output_path
            generation.completed_at = datetime.now()
            
            db.commit()
            
            return {
                "success": True,
                "asset_id": asset.id,
                "generation_id": generation.id,
                "output_path": output_path,
                "metadata": asset.metadata,
            }
        
        except Exception as e:
            generation.status = GenerationStatus.FAILED.value
            generation.error_message = str(e)
            db.commit()
            raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

import io

