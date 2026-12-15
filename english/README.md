# 英語學習 — ULT V1.2

公開網站以共用唯讀學習播放器及課程 JSON 提供英文學習。`courses/catalog.json` 為課程索引；各課程由 `player.html?course=<id>` 載入。教材生成、增修刪、時間／文字校正及校正 JSON 匯入匯出僅供私有 ULT；公開端保留影片、純文字、本機影音學習與學習紀錄、必要來源連結。舊公開 generator.js 已停用；完整教材預覽僅由私有 ULT 提供。

教材發布前須人工核對翻譯、時間、音標與公開利用權。YouTube 無法嵌入時保留文字學習模式；舊版 EP03 獨立備援頁已退役，正式 EP03 教材及既有學習紀錄不受影響。

公開站驗收：`node english/tests/schema.test.cjs`、`node tests/home.test.cjs`、`python tests/check_site.py`（僅開發者測試）。
