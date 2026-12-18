"""Copy the seven validated Blender render sheets into the blog's public folder.

Run with Python after Blender tool run/check/render/export for each asset:
python3 assets/models/publish_mistral_scenes.py
"""

from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "public/assets/images/blog/trying-mistral-5"

for name in (
    "desert_relay",
    "reactor_terraces",
    "orbital_gate",
    "ice_array",
    "canyon_habitat",
    "ocean_launch",
    "railgun_warship",
):
    source = ROOT / "reports/blender" / f"mistral_{name}" / "turntable.png"
    shutil.copyfile(source, PUBLIC / f"{name.replace('_', '-')}.png")
