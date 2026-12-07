UVT V1.5 — Production Quality Foundation
1. 完全關閉 CapCut，解壓縮至獨立資料夾，執行 INSTALL_CAPCUT.cmd。獨立註冊，不依賴 EP03，不覆蓋既有專案。
2. 六個合成教學分鏡＋固定三秒品牌片尾，單一原生旁白文字軌六段，無預製音檔。
3. 選取旁白軌做文字轉語音；關閉旁白軌眼睛，核對語音、時間與畫面。片尾無旁白。
4. video_plan.json 原始 AI 契約不變；timeline_plan.json 含片尾；estimated_timeline.json 估算；quality_report.json 結構品質檢查；subtitles.srt 估算字幕不含片尾。
5. RENDER_MP4.cmd 可生成無聲預覽（需 ffmpeg）。本版新工作包不含舊六幕二次同步工具，避免不相容。
6. 結構檢查不等於 CapCut 實機驗收或實際 TTS 驗證。

V1.5 R1：開場可選 focusRect，AI 座標可在 Video Studio 拖曳校正。局部運鏡以原始截圖逐影格合成至獨立照片片段；後續保持固定。沒有可確認座標時不做假放大。來源解析度限制清晰度；建議原生高解析截圖。影片時間、旁白與三秒片尾維持。
