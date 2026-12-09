#!/bin/bash
# 把 promo/*.html 截成同名 PNG（用本機 Google Chrome headless）。
# 用法：promo/render.sh [檔名.html]，不給參數就全部重畫。尺寸從檔名的 寬x高 讀取。
set -euo pipefail
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
files=("$@"); [ ${#files[@]} -eq 0 ] && files=(*.html)
for f in "${files[@]}"; do
  size=$(echo "$f" | grep -oE '[0-9]+x[0-9]+' | head -1)
  [ -z "$size" ] && { echo "略過 ${f}：檔名沒有 寬x高"; continue; }
  "$CHROME" --headless=new --disable-gpu --allow-file-access-from-files --hide-scrollbars \
    --force-device-scale-factor=1 --window-size="${size/x/,}" --virtual-time-budget=5000 \
    --screenshot="$PWD/${f%.html}.png" "file://$PWD/$f" 2>/dev/null
  echo "已輸出 ${f%.html}.png（${size}）"
done
