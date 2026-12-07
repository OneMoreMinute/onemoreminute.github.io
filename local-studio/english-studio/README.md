# ULT V1.3 R1 — 完整載入修復與自訂教材封面

## 使用
- 開啟 VS Code Live Server，瀏覽 http://127.0.0.1:5500/local-studio/english-studio/index.html 。首次按「教材資料夾」，選 `C:\AIEducation\code\english\courses`，允許讀寫。
- Chrome/Edge 的 IndexedDB 記憶上次資料夾權柄。同一瀏覽器 profile、協定、主機、埠號且授權仍有效時，自動讀取；若權限失效，按「教材資料夾」重新授權。首次不能自動選定絕對路徑。
- 新增／修改 → 轉錄稿 → 匯出給 AI 的指令 → 自行交給 AI → 匯入 AI 生成結果 → 預覽、人工核對及勾選 → 儲存。取消無變更時直接返回，有變更時確認。既有教材未修改轉錄稿時保留原始 raw；若需移除舊教材的章節文字，請先編輯轉錄稿並重新生成。
- 同起始秒數字幕依原順序合併，不去除重複口語。對同一行尾的明確「第 N 章節：標題」標記及已知介面文字做隔離；若原稿同一行將章節標題與後續口語黏合，請人工核對清理紀錄。其他不合法或逆序的時間仍提示。相同起點且皆有明示終點時採較大終點；混合明示及推算終點則依下一 cue 推算。
- `local-studio/` 整個目錄受 Git 忽略；舊的 english/generator.html、專用腳本、測試與 legacy.html 退役。請使用 VS Code 檢查差異再 Commit & Sync Changes；不要強制 add 本機管理目錄。若需在另一台電腦安裝 Studio，使用本更新包，不依賴 Git clone。
- 若 Live Server 尚未設定，在 Workspace Settings JSON 既有 `liveServer.settings.ignoreFiles` 中加入 `**/courses/**`，重啟 Live Server。避免寫入兩份 JSON 中途重新整理。若有 `.ult-recovery.json`，先按復原，勿提交。
- 保留 V1.1 CRUD 原子檔案寫入及跨檔案復原紀錄（不是跨檔案原子交易）；公開播放器及既有課程不變。避免同時在多個頁面或外部編輯器修改教材。

## 封面
- 新增／修改時可選擇 JPG、PNG、WebP，瀏覽器等比例縮放並以深色留邊補成 1280×720 WebP。預覽後勾選人工確認及儲存；只修改封面不必重新生成教材。
- 預設 YouTube 縮圖；舊 EP03 封面未設定前保持不變。按「使用 YouTube 縮圖」可取消自訂。
- 自訂封面存於 `english/courses/<教材ID>-cover.webp`，目錄增加選填 `cover` 與 `coverVersion`，不改教材 JSON 契約。首頁及英語學習列表讀取同一設定。取消編輯不寫入；刪除教材／切回 YouTube 時一併清理自訂圖片。
- 封面變更納入交易復原；不要提交 `.ult-recovery.json`。若在其他頁面或編輯器同時修改資料，先關閉其他操作。

## 驗收
Node：`node local-studio/english-studio/tests/transcript.test.cjs`（22）、`node local-studio/english-studio/tests/ult.test.cjs`（16）、`node local-studio/english-studio/tests/course-store.test.cjs`（13）、`node local-studio/english-studio/tests/folder-memory.test.cjs`。公開站另執行原有 schema/home/site tests。
實際 Windows File System Access API 原生授權、跨工作階段保存、Live Server 導覽與部署結果待本機驗收。Chromium 離線測試使用模擬檔案系統和權柄，非原生 Windows 測試。長影片分批生成不在本版範圍。

## R1 完整修復
完整 local-studio 目錄含全部必要模組；base.css 與 schema.js 為既有公開版的相同內容快照，避免管理頁受公開資源缺漏影響。公開 schema 與播放器不改。若將來更新 Schema，需同步更新本機快照。
