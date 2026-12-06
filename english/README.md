# ULT V1.1 — Simplified Course Studio
再學一分鐘 · 英文教材管理。基於 ULT V1.0，保留播放器、課程 JSON Schema、原始字幕校驗；E5 語言引擎維持封存。不呼叫 AI API，不自動操作 Git。

## 首次使用（Windows / VS Code）
1. 解壓更新包至 Repository 根目錄 C:\AIEducation\code。不要覆蓋現有 courses 內容（本更新包不包含任何教材或目錄）。
2. 為避免 Live Server 在寫入多個檔案時重新整理頁面，開啟 VS Code 命令面板（Ctrl+Shift+P）→ Preferences: Open Workspace Settings (JSON)。將 `"liveServer.settings.ignoreFiles": [".vscode/**", "**/*.scss", "**/*.sass", "**/*.ts", "**/*.tsx", "**/courses/**"]` 合併至既有設定物件（如已存在 ignoreFiles，僅新增 `**/courses/**`，不要覆蓋其他設定）。停止並重新啟動 Live Server。此設定只需一次，不會隨網站發布。
3. 使用桌面版 Chrome 或 Edge 開啟 http://127.0.0.1:5500/english/generator.html（埠號依 Live Server）。選擇資料夾 `C:\AIEducation\code\english\courses`，允許讀寫。頁面重開後需重新選擇資料夾；此版不在 IndexedDB 保存檔案授權。
4. 新增 → 貼上影片網址、名稱及字幕，選擇學習程度 → 下載教材任務 JSON。程式自動清理雙重時間戳、已知介面字樣及非語音標記。需要時展開清理紀錄核對。
5. 自行上傳 Request JSON 至 ChatGPT（或能生成檔案的其他 AI）。任務檔已含完整指令及原稿，要求直接生成可下載 UTF-8 教材 JSON。若 AI 未主動執行，可補一句「請執行附件內的教材生成任務並提供可下載 JSON」。
6. 匯入 AI 回傳教材 JSON，系統自動驗證影片、原始字幕、段落時間、翻譯欄位、文法、色塊；預覽、人工核對並勾選確認後儲存。儲存同時更新教材檔與 catalog.json，無需手動搬檔。
7. 修改可直接更改教材名稱，或用載入的原始字幕重新下載任務並匯入新教材。修改須保留原 ID 與影片，其他影片請新增；同影片不同 ID 可在確認後新增。既有正式教材的原文不自動重寫。
8. 刪除選定教材須確認，將同時移除 JSON 與 catalog 紀錄。預覽不修改檔案。操作後核對 VS Code Git diff，再 Commit & Sync Changes。

## 安全與復原
- 僅 localhost／127.0.0.1／::1 開放本機資料夾管理；公開網站不開放管理。File System Access API 須支援的安全環境及使用者同意。不支援時用桌面 Chrome/Edge，不能以普通網頁下載替代直接寫入。
- 資料夾必須名為 courses 且具有合法 catalog.json。請確認選到實際 Repository，不可選其他備份。
- 儲存前檢查原目錄、原教材是否被外部修改及同名未列入目錄檔案；使用同源 Web Locks（如支援）。單次操作在 `.ult-recovery.json` 中暫存兩份檔案的新舊內容，成功後移除。兩檔寫入不是跨檔案原子交易；若中斷，重新連接資料夾後按「復原未完成的儲存」。若外部修改衝突或復原失敗，勿提交、勿刪除復原紀錄，先備份並人工核對。不要同時開多個管理頁或用編輯器修改同一教材。
- 不會修改 Git、其他網站檔案或既有播放器；更新包也不含課程資料。未完成的交易不可發布。
- 語言品質、IPA、時間核音和公開利用權仍須人工審核。既有播放器保留 YouTube 101/150 純文字備援與有權使用的本機影音。學習端無 LLM API 費用，AI 教材製作仍取決於所用服務額度。

## 開發驗收
Node.js 測試（僅開發用，使用者不需安裝）：`node english/tests/course-store.test.cjs`、`node english/tests/ult.test.cjs`、`node english/tests/transcript.test.cjs`、`node english/tests/schema.test.cjs`、`node tests/home.test.cjs`。`python tests/check_site.py`。
13 項 CRUD／交易／任務契約測試使用模擬檔案系統。Chromium 離線介面測試使用實際 HTML/CSS/JS（測試用 loopback 替換與模擬資料夾 API、預覽視窗及 sessionStorage），檢查任務檔實際下載、匯入驗證、人工審核門檻、增修刪及預覽交接資料。Windows 原生資料夾授權、實際檔案寫入、Live Server 自動刷新設定與實際預覽導航需本機驗收。
