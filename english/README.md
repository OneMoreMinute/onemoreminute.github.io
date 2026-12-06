# 英語學習 — ULT V1.2

公開網站以共用播放器及課程 JSON 提供英文學習。`courses/catalog.json` 為課程索引；各課程由 `player.html?course=<id>` 載入。教材生成、增修刪及本機資料夾讀寫工具不包含在公開部署中。

教材發布前須人工核對翻譯、時間、音標與公開利用權。YouTube 無法嵌入時保留文字學習模式；舊版 EP03 獨立備援頁已退役，正式 EP03 教材及既有學習紀錄不受影響。

公開站驗收：`node english/tests/schema.test.cjs`、`node tests/home.test.cjs`、`python tests/check_site.py`（僅開發者測試）。
