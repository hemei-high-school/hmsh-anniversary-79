# hmsh-anniversary-79

彰化縣立和美高級中學建校七十九週年校慶宣傳網頁（115 年 12 月 19 日），以及和高八十週年特刊徵文、老照片舊物徵集。

純靜態網頁（HTML／CSS／JS），不需要建置步驟，任何能原樣提供檔案的主機都能用。

| 檔案 | 用途 |
|---|---|
| `index.html` | 校慶網頁：首屏年輪、當天流程、徵稿、到校須知 |
| `visual-guidelines.html` | 視覺規範：年輪意象、色彩、字體、線條、動態 |
| `assets/site.js` | 年輪產生器、依序進場、視差 |
| `assets/base.css` | 共用色彩與字體變數 |
| `img/hero-1.jpg` | 首屏主照片（今日校景，尚未放入） |
| `img/era-01.jpg` 等 | 老照片時間軸；年份與說明在 `index.html` 的 `data-y`、`data-cap` 修改，規格見視覺規範「版面與照片」 |

本機預覽：`python3 -m http.server` 後開 `http://localhost:8000`（直接雙擊 HTML 也能看，但字型與部分功能以伺服器開啟為準）。

注意：首屏效果靠整頁捲動驅動，請用獨立網址分享，不要用 iframe 嵌入其他網站。
