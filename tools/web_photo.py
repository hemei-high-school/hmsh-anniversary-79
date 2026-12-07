"""把原始照片轉成網頁用 JPG：依 EXIF 轉正、縮到指定長邊、品質 80、不帶 EXIF（去掉 GPS 與相機資訊）。

用法（不需要 venv，uvx 會臨時帶 Pillow）：
  uvx --with pillow --from python python -I tools/web_photo.py 原始檔.jpg img/era-73.jpg 1100
長邊建議：老照片／現在照片 1100、照片牆 1400、首屏 hero-1 2400。
裁切（例如 era-58 只留左半校門）請另外處理，見 Obsidian 筆記〈115校慶宣傳網頁〉。
"""
import sys
from PIL import Image, ImageOps

src, dst, long_side = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
im.thumbnail((long_side, long_side), Image.LANCZOS)
im.save(dst, "JPEG", quality=80, optimize=True, progressive=True)
print(dst, im.size)
