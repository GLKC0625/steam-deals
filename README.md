# Steam 遊戲價格查詢系統

台灣區 Steam 特價查詢。GitHub 每 3 小時抓一次資料並更新網站，不需自備伺服器。

## 上線步驟（用電腦，只需做一次）
1. 註冊或登入 https://github.com ，建立一個 **Public** 的新儲存庫（例如 `steam-deals`）。
2. 進儲存庫 Settings → Pages → Build and deployment → Source 選 **GitHub Actions**。
3. 上傳 `index.html`、`fetch_deals.py`、`README.md`（Add file → Upload files）。
4. Add file → Create new file，檔名輸入 `.github/workflows/update.yml`（含斜線），貼上同名檔案的內容後 Commit。
5. 到 Actions 分頁，等「更新 Steam 特價」出現綠色勾勾（沒有自動跑就按 Run workflow）。
6. 網址是 `https://你的帳號.github.io/steam-deals/`，傳給大家即可。手機可「加到主畫面」。

## 注意事項
- 拿到連結的人都能查，網址與程式碼是公開的。
- Steam 只提供優惠**結束**時間，沒有開始時間。
- 使用的 Steam API 未正式列在公開文件，Valve 改版時可能需要修改程式。更新失敗時，網站會保留上一次的資料。
- 儲存庫 60 天沒有任何變動時，GitHub 會暫停排程；到 Actions 分頁重新啟用即可。

## 本機測試
    python fetch_deals.py && cp index.html site/ && python -m http.server -d site
開啟 http://localhost:8000
