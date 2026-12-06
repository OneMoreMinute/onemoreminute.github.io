# 再學一分鐘 | One More Minute — Website V1.0 / EP04 E4.1

完整靜態網站，建議單一 Git 工作樹 `C:\AIEducation\code`。

## 安裝與 Git

若目錄尚未存在或為空，先 clone 現有品牌首頁 Repository，以保留遠端歷史：

```powershell
New-Item -ItemType Directory -Force C:\AIEducation | Out-Null
cd C:\AIEducation
git clone https://github.com/OneMoreMinute/onemoreminute.github.io.git code
cd code
git status
```

若 code 已有資料，請勿覆蓋未提交變更；確認 `git remote -v`，先備份、同步或使用暫存分支。解壓 ZIP 內容到 code 根目錄，保留 `.git`，不刪除既有檔案。VS Code 開啟該目錄，檢查差異。

## 本機預覽

```powershell
cd C:\AIEducation\code
py -3 -m http.server 8000 --bind 127.0.0.1
```

瀏覽 http://127.0.0.1:8000/ ，也可以 VS Code Live Server。不要直接雙擊 HTML：課程 JSON 需要 HTTP。

- `/`：品牌首頁、搜尋和分類、全部課程。
- `/cell/`：原始 V2.3 細胞教材，僅新增站內導覽；內嵌圖像保留。
- `/english/`：英文課程目錄。
- `/english/player.html?course=jensen-huang`：共用播放器及 EP03。
- `/english/legacy.html`：原版 EP03 備援（導覽改為相對路徑）。
- `/english/generator.html`：協作式教材產生器。

## 發布注意事項（重要）

原 GitHub 有三個獨立 Repository：品牌首頁、cell、english。此包選擇整合為品牌首頁 Repository 的子目錄，而不是在根目錄建立三個 nested Git repository。現有 `/cell/`、`/english/` 獨立 Project Pages 可能仍對外提供舊站，不能假定根站 push 便能接管這兩個網址。先本機驗收，保留三個 repo 歷史並備份；再確認 GitHub Pages 設定與公開路由。建議以暫存分支測試，合併 main 後確認根站，再在受控切換時處理舊 Project Pages（保留 repository，不直接刪除）。若舊專案仍提供路由，需確認停止舊 Pages 後根站相應路徑正常，或維持三站分別部署。不要使用 force push。GitHub Pages 設定使用 main / root（若已有 Actions，依現有設定）。本 ZIP 不包含 `.git`，也不會執行 Git 操作。

## 增加英文教材

產生器輸入 URL 與含時間的原稿 → 複製 Prompt 到 ChatGPT → 匯入 AI 回傳的 JSON → 結構與原文校驗 → 預覽 → 人工核對時間、翻譯、權利 → 匯出教材 JSON 與更新的 catalog.json。將兩者放到 `english/courses/`，確認 catalog 保留舊課程。首頁與英文目錄讀取同一份索引，新增後不用改首頁 HTML。公開頁面的產生器不等於伺服器上傳功能；匯入資料在瀏覽器處理，發布由你在 VS Code commit/push。無 API 金鑰、無 GitHub Token。不可將敏感資料或未獲授權的逐字稿提交至公開站。

## 驗收

執行 `node english/tests/schema.test.cjs`（可選，需 Node.js）。執行 `py -3 tests/check_site.py` 進行檔案/目錄及教材一致性檢查。請人工測試手機、YouTube 播放同步、錄音權限及發布後路由。原始 EP03 時間暫估、未核音，公開利用權待確認。

本次離線測試：原始兩份 HTML 的內嵌 script 完全相同；品牌 logo/banner 位元組一致；EP03 lesson/raw 完全一致；內部連結、JSON schema、JavaScript 語法、首頁新增課程與分類搜尋的 DOM stub 測試通過。Chromium localhost 導覽被管理政策阻擋，尚未完成真正的 GUI、播放與錄音驗收。可選執行 `node tests/home.test.cjs` 重現首頁邏輯測試。
