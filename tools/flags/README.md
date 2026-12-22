# 旗幟飄揚影片（`img/live-67-hall.mp4`）

民國 67 年校門入口照片裡的 12 面旗，用照片自己的紋理做成 8 秒循環影片。

1. `src/flags.py`（Codex 製作）：逐面描出旗子遮罩、取出旗面紋理、保留前景旗桿。
2. `src/plate.py`：旗子移開後會露出的背景，取自 `plate/gen.jpg`（AI 生圖，移除旗子的同一場景），對位校色後**只填進旗子原本遮住的範圍**。其餘畫面是原照片。
3. `src/wind.py`：風的動作。要改風力調檔案開頭的 `MOVE`（擺幅）、`SHADE`（皺褶明暗）、`F1`／`F2`（快慢，必須是整數，首尾才接得起來）。目前 .30 是定案的「微乎其微」；1 是明顯飄揚，看起來會假。

重跑（在本資料夾）：

    cp ../../img/live-67-hall.jpg source.jpg; mkdir -p work
    alias pyr='uv run --with opencv-python-headless --with numpy --with pillow python'
    pyr src/plate.py && pyr src/wind.py 1600 ../../img/live-67-hall.mp4 192 14

被旗子遮住的背景是 AI 估補，不是史料；要引用校史照片請用原始檔。
