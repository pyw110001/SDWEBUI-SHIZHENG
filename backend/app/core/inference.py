"""
推理服务核心 - Diffusers Pipeline 管理
"""
import os
import torch
from typing import Optional, Dict, Any, Tuple
from PIL import Image
import numpy as np
from pathlib import Path
from diffusers import (
    StableDiffusionXLImg2ImgPipeline,
    StableDiffusionXLInpaintPipeline,
    AutoPipelineForImage2Image,
    AutoPipelineForInpainting,
)
from diffusers.utils import load_image
from app.core.config import settings
import asyncio
from concurrent.futures import ThreadPoolExecutor

class InferenceService:
    """推理服务单例"""
    _instance = None
    _pipelines: Dict[str, Any] = {}
    _executor = ThreadPoolExecutor(max_workers=settings.MAX_CONCURRENT_JOBS)
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.dtype = torch.float16 if settings.USE_FP16 and self.device == "cuda" else torch.float32
        print(f"🔧 推理设备: {self.device}, 数据类型: {self.dtype}")
    
    def _get_pipeline_key(self, model_name: str, task: str) -> str:
        """生成 pipeline 缓存键"""
        return f"{model_name}_{task}"
    
    def _load_pipeline(self, model_name: str, task: str = "img2img"):
        """加载 pipeline（带缓存）"""
        cache_key = self._get_pipeline_key(model_name, task)
        
        if cache_key in self._pipelines:
            return self._pipelines[cache_key]
        
        print(f"📦 加载模型: {model_name} (任务: {task})")
        
        try:
            if task == "img2img":
                if model_name == "z-image-turbo":
                    # Z-Image-Turbo 使用 AutoPipeline（示例模型，实际需替换为真实模型路径）
                    # 注意：这里使用示例模型，实际部署时需要替换为真实模型
                    pipeline = AutoPipelineForImage2Image.from_pretrained(
                        "runwayml/stable-diffusion-v1-5",  # 临时使用 SD 1.5 作为示例
                        torch_dtype=self.dtype,
                        cache_dir=settings.MODEL_CACHE_DIR,
                    )
                elif "sdxl" in model_name.lower():
                    pipeline = StableDiffusionXLImg2ImgPipeline.from_pretrained(
                        "stabilityai/stable-diffusion-xl-base-1.0",
                        torch_dtype=self.dtype,
                        cache_dir=settings.MODEL_CACHE_DIR,
                    )
                else:
                    # 默认使用 AutoPipeline
                    pipeline = AutoPipelineForImage2Image.from_pretrained(
                        model_name,
                        torch_dtype=self.dtype,
                        cache_dir=settings.MODEL_CACHE_DIR,
                    )
            
            elif task == "inpaint":
                if "sdxl" in model_name.lower():
                    pipeline = StableDiffusionXLInpaintPipeline.from_pretrained(
                        "stabilityai/stable-diffusion-xl-inpainting-0.1",
                        torch_dtype=self.dtype,
                        cache_dir=settings.MODEL_CACHE_DIR,
                    )
                else:
                    pipeline = AutoPipelineForInpainting.from_pretrained(
                        model_name,
                        torch_dtype=self.dtype,
                        cache_dir=settings.MODEL_CACHE_DIR,
                    )
            else:
                raise ValueError(f"不支持的任务类型: {task}")
            
            # 移动到设备
            pipeline = pipeline.to(self.device)
            
            # CPU offload（如果启用）
            if settings.ENABLE_CPU_OFFLOAD:
                pipeline.enable_model_cpu_offload()
            else:
                pipeline.enable_attention_slicing()
            
            # 缓存 pipeline
            self._pipelines[cache_key] = pipeline
            print(f"✅ 模型加载完成: {cache_key}")
            return pipeline
        
        except Exception as e:
            print(f"❌ 模型加载失败: {e}")
            raise
    
    async def generate_img2img(
        self,
        input_image: Image.Image,
        prompt: str,
        negative_prompt: Optional[str] = None,
        model_name: str = None,
        width: int = 1024,
        height: int = 1024,
        num_inference_steps: int = 20,
        guidance_scale: float = 7.5,
        denoise_strength: float = 0.75,
        seed: Optional[int] = None,
        mode: str = "visual_first",
    ) -> Image.Image:
        """图生图"""
        model_name = model_name or settings.DEFAULT_MODEL
        
        # 模式限制
        if mode == "strict_layout":
            denoise_strength = min(denoise_strength, settings.DENOISE_STRENGTH_STRICT_MAX)
        else:
            denoise_strength = min(denoise_strength, settings.DENOISE_STRENGTH_VISUAL_MAX)
        
        # 分辨率限制
        width = min(width, settings.MAX_RESOLUTION)
        height = min(height, settings.MAX_RESOLUTION)
        
        # 调整输入图片尺寸
        input_image = input_image.resize((width, height), Image.Resampling.LANCZOS)
        
        # 加载 pipeline
        pipeline = self._load_pipeline(model_name, "img2img")
        
        # 生成随机种子
        if seed is None:
            generator = torch.Generator(device=self.device).manual_seed(torch.randint(0, 2**32, (1,)).item())
        else:
            generator = torch.Generator(device=self.device).manual_seed(seed)
        
        # 异步执行推理
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            self._executor,
            lambda: pipeline(
                prompt=prompt,
                negative_prompt=negative_prompt,
                image=input_image,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                strength=denoise_strength,
                generator=generator,
            ).images[0]
        )
        
        return result
    
    async def generate_inpaint(
        self,
        base_image: Image.Image,
        mask_image: Image.Image,
        prompt: str,
        negative_prompt: Optional[str] = None,
        model_name: str = None,
        num_inference_steps: int = 20,
        guidance_scale: float = 7.5,
        strength: float = 0.75,
        seed: Optional[int] = None,
    ) -> Image.Image:
        """局部编辑（Inpainting）"""
        model_name = model_name or settings.DEFAULT_MODEL
        
        # 确保 mask 是单通道
        if mask_image.mode != "L":
            mask_image = mask_image.convert("L")
        
        # 确保尺寸一致
        if base_image.size != mask_image.size:
            mask_image = mask_image.resize(base_image.size, Image.Resampling.NEAREST)
        
        # 加载 pipeline
        pipeline = self._load_pipeline(model_name, "inpaint")
        
        # 生成随机种子
        if seed is None:
            generator = torch.Generator(device=self.device).manual_seed(torch.randint(0, 2**32, (1,)).item())
        else:
            generator = torch.Generator(device=self.device).manual_seed(seed)
        
        # 异步执行推理
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            self._executor,
            lambda: pipeline(
                prompt=prompt,
                negative_prompt=negative_prompt,
                image=base_image,
                mask_image=mask_image,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                strength=strength,
                generator=generator,
            ).images[0]
        )
        
        return result

# 全局单例
inference_service = InferenceService()

