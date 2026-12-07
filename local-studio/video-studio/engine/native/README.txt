UVT V1.5 — Production Quality Foundation
1. 完全關閉 CapCut，解壓縮至獨立資料夾，執行 INSTALL_CAPCUT.cmd。獨立註冊，不依賴 EP03，不覆蓋既有專案。
2. 六個合成教學分鏡＋固定三秒品牌片尾，單一原生旁白文字軌六段，含獨立測驗音效，無預製旁白。
3. 選取旁白軌做文字轉語音；關閉旁白軌眼睛，核對語音、時間與畫面。片尾無旁白。
4. video_plan.json 原始 AI 契約不變；timeline_plan.json 含片尾；estimated_timeline.json 估算；quality_report.json 結構品質檢查；subtitles.srt 估算字幕不含片尾。
5. RENDER_MP4.cmd 可生成含測驗音效、無旁白的預覽（需 ffmpeg）。R4.1 七幕同步工具見下方，舊六幕工具不適用。
6. 結構檢查不等於 CapCut 實機驗收或實際 TTS 驗證。

V1.5 R1：開場可選 focusRect，AI 座標可在 Video Studio 拖曳校正。局部運鏡以原始截圖逐影格合成至獨立照片片段；後續保持固定。沒有可確認座標時不做假放大。來源解析度限制清晰度；建議原生高解析截圖。影片時間、旁白與三秒片尾維持。

V1.5 R2：原句取景與目標框選分開，舊版只有 focusRect 不做自動運鏡；可在介面拖曳選擇原句區塊。原句內精準框選需新版兩組座標。分鏡逐步揭露採估算時間，不是實際 TTS 同步；英文目標精確匹配高亮，測驗選項一起出現。保留單一旁白軌、原始時長、三秒透明 Logo 片尾。

V1.5 R3：開場靜止 30 幀、局部推近 45 幀、定格至少 24 幀；測驗最後三秒顯示 3、2、1，答案首幀顯示第一個正解並有局部綠色轉場提示。獨立音效軌含三個倒數提示及答案提示，可單獨靜音。音效原創合成；仍需核對實際 TTS 不侵入倒數。

V1.5 R3.1：匯出前預檢與單次匯出資源快照、精確錯誤與進度提示，保留 R3 音軌與運鏡；未改動 CapCut 安裝流程。

V1.5 R4：預設原創 100 BPM 背景音樂獨立音軌，英文朗讀降音量，倒數及片尾回升，末段淡出。可於 Video Studio 關閉或在 CapCut 調整。預覽 MP4 混合測驗音效及背景音樂，不含 TTS。音量依分鏡預估而非實際語音偵測；CapCut 正式發布輸出需人工確認直式 4K、60 FPS；內部素材仍為 1080p、30 FPS。

V1.5 R4.1 — Actual TTS clip timing
1. 先使用此版匯出新的原始工作包並安裝。保留解壓縮後的原始工作包，不要刪除。
2. 在 CapCut 選原生旁白文字軌生成六段語音；不要額外加入其他音軌或改變語速。儲存並完全關閉 CapCut。
3. 原始工作包內執行 SYNC_R41.cmd。需要 Python 3.8+ 與 PATH 上的 ffmpeg。R4.4 自動搜尋已完成配音的專案；自訂位置可加 --project-root 或 --draft。不要輸入混音成片 MP4。
4. 工具只讀取已儲存草稿，確認原專案 ID，或跨版本完整任務 ID 和六段旁白內容，優先 text_id，否則依原場景起點唯一匹配六段新增音訊。失敗即停止。若草稿格式不相容，可用六個獨立旁白音檔（依場景順序），例如 SYNC_R41.cmd --voices "1.wav" "2.wav" "3.wav" "4.wav" "5.wav" "6.wav"。需自行確認語音內容與順序。
5. 產生旁邊的新 -r44- 資料夾，再執行其 INSTALL_CAPCUT.cmd。新的草稿已包含實際 TTS，不要再次文字轉語音。確認音量與發音、揭露、倒數後，直式 4K/60 FPS 正式輸出。
6. 實際語音 clip 長度用於分鏡，逐行揭露仍按比例估計，並非逐字辨識。維持開場 30+45+至少24幀、倒數 90 幀、片尾 90 幀。原始音檔不改動；校正版保留可驗證的裁切及固定播放速度（FFmpeg atempo），校正版音訊轉成單聲道 48 kHz PCM，不保留 CapCut 的音效加工。同步報告 sync_timeline.json、字幕 subtitles.srt、SHA256 清單 manifest.json。estimated_timeline.json 保留初次預估供對比。

V1.5 R4.2 — Installation reliability and technical output audit
新工作包請解壓至全新的空資料夾，不可直接把 CapCut 已安裝草稿當作原始工作包。安裝器列出缺漏／意外檔案；只忽略未列入 manifest 的 Thumbs.db、desktop.ini、.DS_Store；仍檢查全部清單 SHA256。舊專案已刪除可正常重新安裝；若登錄只殘留同一個已不存在的目標路徑，會在原索引備份及交易式更新流程中替換該紀錄；其他衝突及現存目標不覆蓋。
AUDIT_OUTPUT.cmd 可直接拖入成片 MP4 或執行後輸入路徑；需 ffmpeg 和 ffprobe。R4.2 歷史門檻為 1080x1920、30 fps；R4.3 已以以下正式發布 profile 取代。可用 AUDIT_OUTPUT.cmd "video.mp4" --timeline timeline_plan.json --out audit.json 檢查預計長度並保存結果。Exit 0 技術門檻通過、2 需複核、1 執行錯誤。音量門檻為內部檢查值，非平台規範。不能驗證逐字同步、音樂／旁白比例、畫面可讀性及 CapCut 實機播放。SYNC_R41.cmd 保留原名稱與操作方式。

V1.5 R4.3 — Runtime & Path Compatibility
保留 SYNC_R41.cmd；解析 CapCut ##_draftpath_placeholder_<UUID>_## 為選取草稿所在資料夾。正常路徑優先，若不存在，僅在該專案內依完整檔名唯一定位；多重匹配、缺檔、非本機或不安全路徑停止。仍需六段 TTS 與 R4.4 專案識別及文字契約一致。
SETUP_ENV.cmd 檢查 Python、ffmpeg 和 ffprobe；支援 PATH、UVT_FFMPEG_DIR、工作包 bin、常見 WinGet 路徑及使用者指定位置。SETUP_ENV.cmd --bin "C:\ffmpeg\bin" 保存工具位置至 %LOCALAPPDATA%\UVT\runtime.json；--install 才會明確呼叫 winget 安裝，未指定不會自行下載或修改全域 PATH。診斷報告 runtime_diagnostic.json 位於同一 UVT 資料夾。
正式輸出：2160x3840、平均 60 FPS、H.264、MP4；內部製作素材仍為 1080x1920、30 FPS（不聲稱原生 4K/60 細節）。AUDIT_OUTPUT.cmd "video.mp4" 預設正式模式；低解析度傳送樣本使用 AUDIT_OUTPUT.cmd "sample.mp4" --profile sample，解析度/幀率/編碼/容器標為 NOT_ASSESSED，不得視為正式成片通過。Exit 0 正式技術門檻通過或 SAMPLE_ONLY，2 需複核，1 執行錯誤。可加 --timeline timeline_plan.json --out audit.json；timeline 仍以 30 FPS 內部時間基準換算。

V1.5 R4.4 — TTS Compatibility & Project Recovery
原工作包執行 SYNC_R41.cmd；預設搜尋 CapCut 本機專案根目錄，單一完整預檢通過者自動使用，多個合格者需選擇，無合格者可手動指定。跨版本僅接受精確完整 Request ID 命名及唯一相同順序六段旁白；不同教材、未知附加音軌、配對歧義停止。自訂位置：SYNC_R41.cmd --project-root "D:\CapCut\Projects\com.lveditor.draft"；或 --draft "完整專案路徑\draft_content.json"。
先做預檢可加 --preflight-only；每次保存 sync_preflight.json（含失敗項目）。FFprobe 長度供診斷，實際解碼樣本決定可播放長度；超出檔尾的宣告範圍只取實有樣本並記警告，保留有效裁切；固定速度需符合 source/target，變速曲線、反向及不一致區間不保證支援。六段全數通過及原工作包完整性核對才建立新包。不覆寫已配音專案。正式稽核仍為 2160×3840、60 FPS。

V1.6 R1：正式畫面移除右上角 EP 日期；任務識別仍保留。新版專案命名 v16r1，跨版本同步支援 v15r*、v16r* 與 r41。既有渲染圖片須重新匯出才能移除日期。正式成片規格不變：直式 4K/60 FPS H.264 MP4。

V1.6 R2：此工作包可由單筆或批次佇列生成，均保持獨立 Request ID、Draft、manifest 及 TTS 同步／正式成片稽核工具。批次生成不代表已配音或已發布。

UVT V1.6 R3 — BATCH_CAPCUT.cmd：關閉 CapCut，選擇已解壓工作包的共同父資料夾（最多 20 筆）。1 批次安裝、2 檢查實際 TTS、3 同步已就緒任務。同步包預設存於 UVT_SYNCED；再選該資料夾執行 1 安裝。TTS 仍須在 CapCut 手動生成。保留原始草稿及 4K/60 FPS 稽核。每次執行輸出 UVT_batch_*_report.json；多個匹配 TTS 專案不自動猜測。

UVT V1.6 R4 — BATCH_CAPCUT.cmd：選 EP4 等共同父資料夾，遞迴搜尋最多八層／20 筆任務；不進入 Draft。1 安裝原包、2 預檢、3 同步、4 安裝校正包、5 正式 MP4 稽核、6 狀態總表。4–6 會搜尋 UVT_SYNCED。正式 MP4 放在任務資料夾中、工作包之外。完整校正版專案名稱完全匹配時自動配對（仍不能證明內容）；其他檔名互動選擇，或 --mapping 指定 JSON object（完整 requestId: 相對於選定父資料夾的 MP4 路徑）。相同任務有多個校正版本時需隔離欲驗收版本，不自動猜測。--retry-failed 僅重用相同 MP4、manifest、sync_timeline SHA256 與 draft ID 的既有正式 PASS。時間容差 0.1 秒，4K/60 FPS H.264 MP4 及既有音量標準。6 不重新解碼，僅讀取可核對的稽核證據與安裝狀態，無同步包的 TTS 狀態不宣告完成。TECHNICAL_PASS 不證明內容、旁白同步、可讀性或已發布。

UVT V1.6 R4.1 — MP4 auto pairing: 完整校正版檔名優先；其次以唯一完整或截短 daily UUID 自動辨識（至少 8-4-4 共 16 個十六進位字元），同任務資料夾優先；多候選仍歧義時人工選擇。其他任務 ID、未知或過短 ID、已知錯誤版本、跨任務資料夾的泛用名稱均不得強行配對。舊 USER_MAPPING 衝突會在 pairingWarnings 記錄並重新配對；舊 R4 PASS 不直接重用。新自動配對標記 UNIQUE_REQUEST_ID_PREFIX。人工選擇顯示 FFprobe 片長（若可讀）與預期片長；片長不當作身份證明。每支 MP4 僅可配對一次。選 5 重新稽核、6 顯示狀態；不需要重匯出或配音。正式 2160x3840 / 60 fps / H.264 MP4 與 0.1 秒容差不變。檔名識別不能證明實際內容或同任務的截短名稱屬於最新校正版。

V1.6 R5：中央 BATCH_CAPCUT.cmd 仍為 1–6。批次報告版本改為 R5；有原始工作包的 install/scan/sync 報告包含原始 manifest SHA256，有同步收據的 audit/status 證據包含同步來源 manifest SHA256，若目前原始包與收據不符則攔截。舊同步包無收據時不聲稱有來源指紋。GUI 可直接匯入已驗收的 R4.1 或新版報告；R5 工具不沿用 R4.1 舊稽核快取，必要時重新執行 5 再 6。保留原 SYNC_R41.cmd 同步引擎與草稿名稱，不需重新配音。
