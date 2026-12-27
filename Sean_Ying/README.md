# 作品集維護

- 正式唯一編輯來源：`Sean_Ying/index.html`。
- 面試版正式入口：`career/index.html`；舊入口 `Sean_Ying/career/index.html` 維持相容，兩份都是自動生成，勿直接修改。
- 每次修改正式頁面後，執行 `node tests/sync_portfolio_career.cjs`，將兩份生成結果與正式原始頁一併提交。
- 執行 `node tests/sync_portfolio_career.cjs --check` 或 `node --test tests/portfolio-career.test.cjs` 驗證兩份同步。
- `/career/` 無須 URL query；舊版 `/Sean_Ying/career/` 及 `/Sean_Ying/?view=career` 連結繼續有效。面試頁使用 noindex，並以 `/career/` 為 canonical，但非存取限制。兩版本共享圖檔及字型資產。
