"""
图片处理工具
"""
from PIL import Image
import numpy as np
from typing import Tuple, Optional
import io
import base64

def resize_image(image: Image.Image, max_size: int = 1024) -> Image.Image:
    """调整图片尺寸，保持宽高比"""
    width, height = image.size
    if max(width, height) <= max_size:
        return image
    
    if width > height:
        new_width = max_size
        new_height = int(height * (max_size / width))
    else:
        new_height = max_size
        new_width = int(width * (max_size / height))
    
    return image.resize((new_width, new_height), Image.Resampling.LANCZOS)

def image_to_base64(image: Image.Image, format: str = "PNG") -> str:
    """图片转 base64"""
    buffered = io.BytesIO()
    image.save(buffered, format=format)
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/{format.lower()};base64,{img_str}"

def base64_to_image(base64_str: str) -> Image.Image:
    """base64 转图片"""
    if "," in base64_str:
        base64_str = base64_str.split(",")[1]
    img_data = base64.b64decode(base64_str)
    return Image.open(io.BytesIO(img_data))

def create_mask_from_alpha(image: Image.Image) -> Image.Image:
    """从 RGBA 图片提取 mask"""
    if image.mode == "RGBA":
        return image.split()[3]  # Alpha 通道
    elif image.mode == "L":
        return image
    else:
        # 转换为灰度作为 mask
        return image.convert("L")

def apply_feather_to_mask(mask: Image.Image, feather_radius: int = 5) -> Image.Image:
    """对 mask 应用羽化效果（使用 PIL 的模糊）"""
    from PIL import ImageFilter
    
    # 使用 PIL 的高斯模糊
    if feather_radius > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(radius=feather_radius))
    return mask

