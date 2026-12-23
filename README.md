# hmsh-anniversary-79

彰化縣立和美高級中學邁向建校八十週年的網頁：八十週年特刊徵文、老照片與舊物徵集、校慶意見調查。原為 79 週年校慶（115 年 12 月 19 日）宣傳網頁，校慶後改版；當時的版本在 git tag `v79`。repo 與網址保留「79」，因為已經對外發出的連結與 QR 都指向它。

純靜態網頁（HTML／CSS／JS），不需要建置步驟，任何能原樣提供檔案的主機都能用。

| 檔案 | 用途 |
|---|---|
| `index.html` | 網頁：首屏年輪、光陰（老校景）、這一年、徵稿、頁尾意見調查 |
| `visual-guidelines.html` | 視覺規範：年輪意象、色彩、字體、線條、動態 |
| `assets/site.js` | 年輪產生器、依序進場、視差 |
| `assets/base.css` | 共用色彩與字體變數。預設是 80 週年黛藍；79 週年的綠用 `<html data-tone="79">` |
| `assets/livephoto.js` | 起風的老照片：`<img data-live>` 上疊 WebGL 畫布，只讓 `data-wind` 圈出的枝葉、`data-people` 標出的人物輕輕動（範圍不可碰到建築）；建築為主的照片改用 `class="kb"` 緩慢推近；不支援 WebGL 或減少動態時顯示原圖 |
| `img/live-67-hall.mp4` | 「光陰」第二張的旗幟飄揚影片，疊在同名照片上；做法與重跑方式見 `tools/flags/README.md` |
| `img/live-<民國年>-*.jpg` | 會動的大張老校景：67-yard 是首屏，62-gate、67-hall、82-shade 是「光陰」段 |
| `img/era-<民國年>.jpg` | 老照片時間軸；`index.html` 的 `data-y`＝民國年 − 36、`data-cap` 寫地點 |
| `img/now-*.jpg`、`img/g-*.jpg` | 時間軸終點的「現在」照片、「這一年，在和高」照片牆 |
| `promo/banner-80-2000x400.html`、`promo/footer-80-2400x800.html`、`promo/footer-80-school-site.snippet.html` | **目前版本**：80 週年黛藍的學校網站 banner 與 footer。產圖同下一列；交付用 @2x 轉 JPG 品質 82。樹心避開學校網站輪播的左右箭頭（約在寬度 7%、92%） |
| `promo/banner-2000x400.html`／`.png` | 79 週年（舊）：學校網站用 banner（紙雕年輪版）；年輪形狀沿用 `assets/site.js`。改完 HTML 執行 `promo/render.sh` 重新截成 PNG（需本機 Google Chrome，尺寸從檔名讀取）；高解析螢幕用 `SCALE=2 promo/render.sh banner-2000x400.html` 輸出 `@2x`（4000×800） |
| `promo/footer-dawn-2400x800.html`／`.png`、`promo/footer-school-site.snippet.html` | 79 週年（舊）：學校網站 footer「迎向 80」：紙雕山丘＋山後升起的橘色太陽＋通往太陽的虛線小路，加高版讓山丘壓住頁面底部（banner 是走過的 79 年，footer 是將來的第 80 年）。背景圖已上傳到學校網站 `open_files/圖書館/資媒組/網站用圖/footer-79.jpg`（@2x 轉 JPG 品質 82：`magick X@2x.png -strip -interlace JPEG -quality 82 X.jpg`），snippet 已填入該網址（中文路徑以百分比編碼） |

照片一律用 `tools/web_photo.py` 轉成 JPG 品質 80 並移除 EXIF（含 GPS）；原始檔留在 Drive `115校慶-行銷/校景變遷`、`精彩照片`。

本機預覽：`python3 -m http.server` 後開 `http://localhost:8000`（直接雙擊 HTML 也能看，但字型與部分功能以伺服器開啟為準）。

注意：首屏效果靠整頁捲動驅動，請用獨立網址分享，不要用 iframe 嵌入其他網站。
