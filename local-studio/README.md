# Local Studio — 共用頁首與入口

將 ZIP 的 `local-studio/` 合併到 `C:\AIEducation\code`，不要將內層 index.html 複製到公開網站根目錄。

- 首頁： http://127.0.0.1:5500/local-studio/index.html
- 英文教材： `english-studio/index.html`
- 短影音： `video-studio/index.html`
- 共用頁首： `shared/header.js`、`shared/shell.css`。

維持原本 Studio 功能與版本，修復英文教材移動後的播放器及 EP03 封面路徑。切換 Studio 前請先儲存或取消編輯；短影音試作頁的未匯出設定不會跨頁保存。

請保留根目錄 .gitignore 的 `/local-studio/`，不要強制提交此資料夾。正式站及教材資料不包含在此更新包內。
