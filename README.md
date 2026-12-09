# hmsh-anniversary-79

彰化縣立和美高級中學建校七十九週年校慶宣傳網頁（115 年 12 月 19 日），以及和高八十週年特刊徵文、老照片舊物徵集。

純靜態網頁（HTML／CSS／JS），不需要建置步驟，任何能原樣提供檔案的主機都能用。

| 檔案 | 用途 |
|---|---|
| `index.html` | 校慶網頁：首屏年輪、當天流程、徵稿、到校須知 |
| `visual-guidelines.html` | 視覺規範：年輪意象、色彩、字體、線條、動態 |
| `assets/site.js` | 年輪產生器、依序進場、視差 |
| `assets/base.css` | 共用色彩與字體變數 |
| `img/hero-1.jpg` | 首屏主照片（運動會進場） |
| `img/era-<民國年>.jpg` | 老照片時間軸；`index.html` 的 `data-y`＝民國年 − 36、`data-cap` 寫地點 |
| `img/now-*.jpg`、`img/g-*.jpg` | 時間軸終點的「現在」照片、「這一年，在和高」照片牆 |
| `img/map.jpg` | 流程段的校園地圖，取自 `hmjh-campus-map` v16-02 無文字底圖；地點標示（點、線、文字卡）寫在 `index.html`，座標是原圖 2560×1807 的像素 |
| `promo/banner-2000x400.html`／`.png` | 學校網站用 banner（紙雕年輪版）；年輪形狀沿用 `assets/site.js`。改完 HTML 執行 `promo/render.sh` 重新截成 PNG（需本機 Google Chrome，尺寸從檔名讀取）；高解析螢幕用 `SCALE=2 promo/render.sh banner-2000x400.html` 輸出 `@2x`（4000×800） |
| `promo/footer-dawn-2400x800.html`／`.png`、`promo/footer-school-site.snippet.html` | 學校網站 footer「迎向 80」：紙雕山丘＋山後升起的橘色太陽＋通往太陽的虛線小路，加高版讓山丘壓住頁面底部（banner 是走過的 79 年，footer 是將來的第 80 年）。背景圖已上傳到學校網站 `open_files/圖書館/資媒組/網站用圖/footer-79.jpg`（@2x 轉 JPG 品質 82：`magick X@2x.png -strip -interlace JPEG -quality 82 X.jpg`），snippet 已填入該網址（中文路徑以百分比編碼） |

照片一律用 `tools/web_photo.py` 轉成 JPG 品質 80 並移除 EXIF（含 GPS）；原始檔留在 Drive `115校慶-行銷/校景變遷`、`精彩照片`。

本機預覽：`python3 -m http.server` 後開 `http://localhost:8000`（直接雙擊 HTML 也能看，但字型與部分功能以伺服器開啟為準）。

注意：首屏效果靠整頁捲動驅動，請用獨立網址分享，不要用 iframe 嵌入其他網站。
