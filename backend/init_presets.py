"""
初始化预设脚本
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import init_db
from app.utils.preset_loader import load_presets_from_json

if __name__ == "__main__":
    print("初始化数据库...")
    init_db()
    
    print("加载预设...")
    preset_path = Path(__file__).parent.parent / "presets" / "presets.json"
    if preset_path.exists():
        load_presets_from_json(str(preset_path))
        print("✅ 预设加载完成")
    else:
        print(f"⚠️ 预设文件不存在: {preset_path}")

