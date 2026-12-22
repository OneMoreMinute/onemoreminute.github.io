ULT 所有課程新到舊更新包｜基準 da942098ecd33a7bc817f06b6d84a0d95dddbe46
用法：先解壓到暫存資料夾；將 ZIP 內 index.html、assets、english、tests 依相同路徑合併覆蓋 C:\AIEducation\code，不要刪除原有整個資料夾。檢視 git diff，正常後 Commit / Push。
本包不含教材內容、catalog.json 或 cell/index.html，不改動既有課程資料。自然科學目前只有細胞一堂，首頁科學篩選仍正常；未來新增自然科學教材在首頁清單填寫 addedAt（ISO 日期時間），新增英語教材也可於目錄新增 addedAt，即可跨類依加入時間排序。既有日期取自首次 Git 登錄；同時間以後追加者優先；未填日期的未知項目依目錄追加順序優先顯示。兩頁共用排序規則，增加 cache busting。
驗證：node JS 語法檢查及 DOM 模擬測試（真實五堂英文＋一堂科學、全部/分類/搜尋、未來課程排序、封面自訂與預設）。未部署，也未改動本機正式原始碼。
