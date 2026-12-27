# 作品集維護

- 正式唯一編輯來源：`Sean_Ying/index.html`。
- 面試版獨立入口：`Sean_Ying/career/index.html` 是自動生成的，勿直接修改。
- 每次修改正式頁面後，執行 `node tests/sync_portfolio_career.cjs`，將生成結果與正式原始頁一併提交。
- 執行 `node tests/sync_portfolio_career.cjs --check` 或`node --test tests/portfolio-career.test.cjs` 驗證同步。
- `career/` 無須 URL query；舊版 `?view=career` 連結繼續有效。面試頁使用 noindex，但非存取限制。兩版本共享圖檔及字型資產。
