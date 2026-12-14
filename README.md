# 可樂吉健康研究所官網

靜態官網專案，部署目標網域：`https://couragehealthlab.com/`

## 檔案結構

```
couragehealthlab-site/
├── index.html                  # 首頁（關於/陪跑/三天體驗/測驗/文章/FAQ）
├── privacy.html                # 隱私權政策
├── 404.html                    # 找不到頁面
├── robots.txt
├── sitemap.xml
├── assets/
│   ├── style.css               # 全站樣式
│   ├── nav.js                  # 手機左側選單
│   ├── articles.js             # 文章搜尋/分類篩選/分批顯示
│   ├── logo.jpg / favicon.png  # 品牌 logo
│   └── teacher.jpg             # 崇銘老師本人照片
└── articles/
    ├── index.html              # 文章列表
    ├── junk-food-calorie-deficit.html
    └── _template.html          # 新文章模板（不要部署為正式頁面亦可，保留無妨）
```

## 部署方式（任選其一）

本站是純靜態 HTML/CSS，沒有 build 步驟，任何靜態主機都能直接部署：

- **Cloudflare Pages**：建立專案 → 上傳此資料夾（或連 Git repo）→ 自訂網域綁 `couragehealthlab.com`，依指示在 Porkbun 設定 DNS。
- **Netlify**：拖放資料夾部署 → Domain settings 綁自訂網域 → 依指示設定 DNS。
- **Vercel**：匯入專案（Framework 選 Other、無 build command、output 為根目錄）→ 綁網域。

部署後檢查：

1. `https://couragehealthlab.com/` 與 `www` 版本都能開啟（建議 www 轉址到根網域）。
2. HTTPS 憑證正常。
3. 測驗、LINE、IG、FB、Threads 連結都能點開。
4. 提交 sitemap 到 Google Search Console：`https://couragehealthlab.com/sitemap.xml`。

## 每日 IG 文章自動更新流程

資料來源已確認：先用 IG 文案大綱與參考資料出處自動產生文章草稿，不先接 Claude 腳本。

1. 崇銘老師照常在 Instagram @meko.hsu 發布衛教 Reel（文案含大綱與參考資料出處）。
2. 每天定時檢查 @meko.hsu 是否有新 Reel，讀取文案大綱、出處、逐字稿、畫面文字、封面與原影片連結。
3. 依 `articles/_template.html` 產生文章草稿：
   - 先直接回答問題，再整理影片重點
   - 保留研究限制：個人實驗、單一個案、動物研究、相關性研究不可寫成普遍結論
   - 實際做法 → 結論 → 延伸閱讀 → IG 原影片連結 → 測驗與 LINE CTA → 參考資料 → 衛教聲明
   - 延伸閱讀（SEO/GEO 內部連結）：結論後、IG 原影片連結前放 2–3 篇主題相關的站內文章，
     用同目錄相對路徑，含完整標題與一句「為什麼接著讀」的理由；不連自己，
     不要每篇都連同一批熱門文，依主題群組選（例：體脂計/基礎代謝、內臟脂肪/褲子緊、
     吃麵/拉麵湯/吃辣、少吃卡關/代謝適應/斷食）
   - 不逐字複製 IG 文案，不加入影片沒說過的判斷，不保證減重效果
4. 人工確認草稿後發布：
   - 新增 `articles/<slug>.html`
   - 下載 Reel 封面 thumbnail 到 `assets/articles/<slug>.jpg`（寬720-900px、<180KB，
     不要 hotlink IG CDN）；文章標題下放 `article-hero` 圖，OG/JSON-LD image 用該圖絕對 URL；
     首頁與文章列表卡片上方放 `article-card-img` 圖片連結
   - `articles/index.html`：新卡片插入 `ARTICLE_CARDS_START` 後第一個位置（最新在前），
     設定 `data-category`、`data-date`、`data-search`（標題、摘要、分類與關鍵字）；
     新分類時在 `.article-filters` 加一顆 `data-article-filter` 按鈕。
     列表支援即時搜尋與分類篩選，預設顯示 12 篇，「載入更多」每次再顯示 12 篇；
     卡片保留在 HTML，無 JS 時全部可見，不需改 `assets/articles.js`。
   - `index.html` 首頁：新卡片插入 `HOME_LATEST_ARTICLES_START` 後第一個位置，
     首頁只保留最新 4 篇，移除第 5 張最舊卡片，避免首頁越變越長。
   - 卡片一律連站內文章，IG 原影片連結只放在文章後段。
   - 回連舊文：新文章發布時，挑 1–2 篇最相關的舊文，在其延伸閱讀加入本篇
     （維持每篇 2–3 篇，必要時替換最不相關的一篇），避免新文成為沒有內部連結的孤島。
   - 在 `sitemap.xml` 加入新 URL 並更新 `lastmod`
5. 重新部署（若主機連 Git repo，push 後自動部署）。

### 文章檔案命名

- slug 用小寫英文、連字號分隔，描述主題：例如 `body-fat-scale-guide.html`、`can-you-eat-noodles.html`。
- 一篇一個 URL，不要用日期當檔名（日期寫在文章 meta 與 JSON-LD）。

## 內容原則

- 全站不提特定直銷品牌名稱；營養補充只寫一般說明，內容與費用於諮詢時說明。
- 不捏造價格、資歷、見證、客戶數，不保證減重結果。
- 星數減脂行動測驗定位為整理行動習慣的工具，不是醫療/心理/營養診斷。
- 嚴重重大疾病或情緒狀態不穩定者，建議先以醫療/專業支持為優先。

## 文章封面圖（2026-12-12 更新）
- 71 篇文章封面已全數改為 AI 生成圖（橫式 16:10、960×600、深綠+米白簡潔插圖、無文字/商標），存於 assets/articles/<slug>.jpg。
- 原 IG 封面備份於 ~/workspace/goals/goal-2/hidden_files/original-covers-backup/。
- 之後每日新文章封面一律用生成圖（依主題生成，process-cover.py 裁切壓縮至 100KB 以下），不再下載 IG 縮圖，避免直式封面被裁切。
