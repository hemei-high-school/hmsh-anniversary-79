#!/bin/bash
# 把 promo/*.html 截成同名 PNG（用本機 Google Chrome headless）。
# 用法：promo/render.sh [檔名.html]，不給參數就全部重畫。尺寸從檔名的 寬x高 讀取。
# SCALE=2 promo/render.sh banner-2000x400.html → 另外輸出 banner-2000x400@2x.png（4000×800，給高解析螢幕）
set -euo pipefail
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SCALE="${SCALE:-1}"
files=("$@"); [ ${#files[@]} -eq 0 ] && files=(*.html)
suffix=""; [ "$SCALE" != "1" ] && suffix="@${SCALE}x"
for f in "${files[@]}"; do
  size=$(echo "$f" | grep -oE '[0-9]+x[0-9]+' | head -1)
  [ -z "$size" ] && { echo "略過 ${f}：檔名沒有 寬x高"; continue; }
  "$CHROME" --headless=new --disable-gpu --allow-file-access-from-files --hide-scrollbars \
    --force-device-scale-factor="$SCALE" --window-size="${size/x/,}" --virtual-time-budget=5000 \
    --screenshot="$PWD/${f%.html}${suffix}.png" "file://$PWD/$f" 2>/dev/null
  echo "已輸出 ${f%.html}${suffix}.png（${size}，×${SCALE}）"
done
