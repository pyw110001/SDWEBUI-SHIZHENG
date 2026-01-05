"""
预设加载工具
"""
import json
import os
from pathlib import Path
from app.core.database import SessionLocal
from app.models import Preset

def load_presets_from_json(json_path: str):
    """从 JSON 文件加载预设到数据库"""
    db = SessionLocal()
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            presets_data = json.load(f)
        
        for preset_data in presets_data:
            # 检查是否已存在
            existing = db.query(Preset).filter(Preset.name == preset_data['name']).first()
            if existing:
                continue
            
            preset = Preset(
                name=preset_data['name'],
                category=preset_data['category'],
                description=preset_data.get('description'),
                prompt_template=preset_data['prompt_template'],
                negative_prompt=preset_data.get('negative_prompt'),
                default_params=preset_data.get('default_params', {}),
                workflow_template=preset_data.get('workflow_template'),
                tags=preset_data.get('tags', []),
                is_system="true",
            )
            db.add(preset)
        
        db.commit()
        print(f"✅ 成功加载 {len(presets_data)} 个预设")
    except Exception as e:
        db.rollback()
        print(f"❌ 加载预设失败: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    # 从项目根目录的 presets 文件夹加载
    base_dir = Path(__file__).parent.parent.parent.parent
    json_path = base_dir / "presets" / "presets.json"
    if json_path.exists():
        load_presets_from_json(str(json_path))
    else:
        print(f"❌ 预设文件不存在: {json_path}")

