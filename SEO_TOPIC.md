# SEO／GEO Phase 1：主題閱讀中心（尚未上線）

基於 preview-staging 建立 seo-topic-hubs 分支。原正式站及 recovery-baseline 不變。

## 新增
- 三個主題閱讀指南（內臟脂肪與腹部健康、體脂計與身體數據判讀、體重卡關與生活習慣），18 篇既有文章、22 組雙向主題關聯。
- 首頁、衛教文章索引、對應三個原分類頁提供可爬取導航。原本 73 篇文章列表與分類篩選保留。
- 每個主題頁有獨立標題與 canonical、description、Open Graph、CollectionPage/ItemList 與 BreadcrumbList，內容是既有文章閱讀安排，未新增臨床論述或虛構審閱者。
- sitemap 新增三個主題頁及既有 /learn 正式內容頁；原 Sitemap 81 URLs → 85 個去重 URL。llms.txt 同步主題頁與 /learn。
- 以 tools/topic_hubs.json 管理閱讀順序；文章同步之後，在測試環境先執行 tools/generate_topic_hubs.py，可依標記更新回鏈、導航、Sitemap，而非手工複製。尚未與 Muse 的自動同步程式整合。
- 既有 ai-health.html canonical 指向 /kit 轉址至 /learn；舊頁與新頁內容有差異，本次不任意合併、刪除或重導向，待確認舊頁內容及實際 Search Console 數據再決定。

## 驗收
- SEO_TOPIC_QA.json：15 個離線檢查通過，包括原 18 篇文章文字和參考文獻未改、雙向連結、JSON-LD、Sitemap、title、單一 H1。
- PREVIEW_QA.json：13 項隔離靜態檢查通過。
- 生成器重複執行後，site/ 檔案 SHA-256 清單無變化。
- 目前 Chromium 未安裝完整，尚無手機互動測試；媒體缺 84 個、線上 Vercel 測試專案建立權限仍受限。Google 實際收錄、曝光及轉換成效均未驗證。

## 本地工作
python3 tools/generate_topic_hubs.py
python3 tools/check_topic_hubs.py
python3 tools/build_preview.py
python3 tools/check_preview_static.py

所有修改僅限開發分支。勿將其直接連結或部署到正式官網。
